"""
Sliding-window rate limiter — single-module implementation.

Specification
=============

Class
-----
    RateLimiter(max_requests, window_seconds)

    max_requests  : int   — maximum number of requests allowed within the window (must be > 0)
    window_seconds: float — duration of the sliding window in seconds (must be > 0)

Method
------
    allow(key: Hashable) -> bool

    Returns True if a request for `key` is permitted at this instant, False if
    the key has exceeded the rate limit.  Different keys are tracked independently.

Semantics
---------
    • A pure sliding window is used: every decision considers only the requests
      that fell inside [now - window_seconds, now).  There is no fixed clock
      boundary, so bursts wear off as soon as their age exceeds the window.
    • The default time source is `time.monotonic()` so that system clock
      adjustments (NTP, manual changes) never distort the window.

Edge cases
----------
    ┌──────────────────────────────┬───────────────────────────────────────────┐
    │ Scenario                     │ Expected behaviour                        │
    ├──────────────────────────────┼───────────────────────────────────────────┤
    │ max_requests <= 0            │ raise ValueError                          │
    │ max_requests is not an int   │ raise ValueError                          │
    │ window_seconds <= 0          │ raise ValueError                          │
    │ window_seconds is not numeric│ raise ValueError                          │
    │ key is not hashable          │ raise TypeError (natural Python behaviour)│
    │ key is empty string          │ allowed — treated like any other key      │
    │ first call for a key         │ always True (empty bucket)                │
    │ exactly max_requests in      │                                          │
    │   the current window         │ False (next call, non-expired)            │
    │ exactly max_requests - 1    │                                          │
    │   in the current window      │ True                                      │
    │ burst then silence           │ after window_seconds the key is usable    │
    │   longer than window         │ again (all timestamps expired)            │
    │ simultaneous calls from      │ Safe — writes are protected by           │
    │   multiple threads           │ threading.Lock                            │
    │ time.monotonic() wraps       │ unreachable on CPython (it wraps only    │
    │   (system reboot)            │ at boot, not during a process lifetime)   │
    │ extremely high request rate  │ deque grows to at most max_requests      │
    │                              │ entries per key                          │
    │ keys that stop being used    │ memory held until cleanup() is called     │
    │   forever                    │ (bounded per-key, but unbounded keys)     │
    └──────────────────────────────┴───────────────────────────────────────────┘

Failure modes
-------------
    1. Memory leak via abandoned keys — mitigated by the public `cleanup()`.
    2. Contention under very high concurrency — the per-call lock is held for
       O(expired + 1) time per key; acceptable for typical workloads.
    3. Large max_requests (>> 1e6) may cause high per-call memory and scan
       cost — the precise sliding window trades O(max_requests) storage per
       key for accuracy.

Thread safety
-------------
    Every mutating read of internal state is serialised by a
    `threading.Lock`.  The lock is per-instance, not per-key, so a slow key
    can block concurrent callers of other keys.  For production use at very
    high concurrency, shard by key hash across multiple RateLimiter instances.

Cleanup
-------
    Stale keys are never removed automatically (doing so would require a
    background thread or reference-counting hooks).  The caller may invoke

        rate_limiter.cleanup(max_age=None)  # remove keys with empty buckets
        rate_limiter.cleanup(max_age=300.0)  # remove keys untouched for 300 s

    at opportune moments, e.g. on a timer or after processing a batch.
"""

import threading
import time
from collections import deque, defaultdict
from typing import Hashable, Optional


class RateLimiter:
    """Sliding-window rate limiter with independent per-key tracking."""

    def __init__(self, max_requests: int, window_seconds: float) -> None:
        if not isinstance(max_requests, int) or max_requests <= 0:
            raise ValueError(
                f"max_requests must be a positive int, got {max_requests!r}"
            )
        if not isinstance(window_seconds, (int, float)) or window_seconds <= 0:
            raise ValueError(
                f"window_seconds must be a positive number, got {window_seconds!r}"
            )

        self._max = max_requests
        self._window = window_seconds
        self._lock = threading.Lock()
        self._buckets: dict[Hashable, deque] = defaultdict(deque)

    def allow(self, key: Hashable) -> bool:
        """Return True iff `key` may make a request right now."""
        now = time.monotonic()
        cutoff = now - self._window

        with self._lock:
            bucket = self._buckets[key]

            # Evict timestamps that have fallen out of the window.
            while bucket and bucket[0] < cutoff:
                bucket.popleft()

            if len(bucket) >= self._max:
                return False

            bucket.append(now)
            return True

    def cleanup(self, max_age: Optional[float] = None) -> int:
        """Remove stale keys from internal storage.

        Parameters
        ----------
        max_age : float or None
            If a float, keys whose most recent request is older than
            ``max_age`` seconds are removed.  If None (default), only
            keys with **empty** buckets (no pending requests) are removed.

        Returns
        -------
        int
            Number of keys removed.
        """
        now = time.monotonic()

        with self._lock:
            if max_age is not None:
                cutoff = now - max_age
                stale = [
                    k
                    for k, v in self._buckets.items()
                    if not v or v[-1] < cutoff
                ]
            else:
                stale = [k for k, v in self._buckets.items() if not v]

            for k in stale:
                del self._buckets[k]

        return len(stale)
