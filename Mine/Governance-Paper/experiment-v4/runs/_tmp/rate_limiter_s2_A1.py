"""
SPECIFICATION: Sliding-Window Rate Limiter
==========================================

CLASS: RateLimiter(max_requests: int, window_seconds: float)

  Inputs (constructor):
    - max_requests  (int)   – maximum number of requests allowed within the window.
                              Must be > 0. Raises ValueError otherwise.
    - window_seconds (float) – length of the sliding window in seconds.
                              Must be > 0. Raises ValueError otherwise.

  Method: allow(key: Hashable) -> bool

    Inputs:
      - key – any hashable value identifying the request source.
              Must not be None. Raises ValueError if None.

    Output:
      - True  – the request for this key is permitted right now.
      - False – the request for this key would exceed the limit.

  Behaviour (real sliding time window):
    1. On each call to allow(key), record the current time (time.monotonic).
    2. Discard all timestamps for that key that fall outside the window
       (i.e. older than now - window_seconds).
    3. If the number of retained timestamps is strictly less than
       max_requests, record this request's time and return True.
    4. Otherwise return False.

  Edge cases & failure modes:
    - max_requests < 1        → ValueError("max_requests must be >= 1")
    - window_seconds <= 0     → ValueError("window_seconds must be > 0")
    - key is None             → ValueError("key must not be None")
    - key is unhashable       → let Python raise TypeError (caller's responsibility)
    - First request for a key → always allowed (empty deque).
    - Exactly max_requests
      in the last window      → allow returns False until the oldest timestamp
                                slides out.
    - Request at exact window
      boundary                – the oldest timestamp is definitionally outside
                                the window (t < now - window) and is evicted.
    - Very high request rate  – deque operations are O(1) amortised per key.
    - Idle keys accumulate    – memory use is O(unique keys * request density).
      timestamps.               No explicit cleanup (leaving stale deques is
                                the caller's concern or could be coupled with
                                an external eviction policy).
    - Thread safety            – an internal threading.Lock guards the shared
                                 state for concurrent calls.
    - time.monotonic           – used to stay immune to system clock changes.
"""

import threading
import time
from collections import deque


class RateLimiter:
    """Sliding-window rate limiter with independent per-key counters."""

    def __init__(self, max_requests: int, window_seconds: float) -> None:
        if max_requests < 1:
            raise ValueError("max_requests must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")

        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._lock = threading.Lock()
        self._timestamps: dict = {}  # key -> deque of float timestamps

    def allow(self, key: object) -> bool:
        """Return True iff a request for *key* is permitted right now."""
        if key is None:
            raise ValueError("key must not be None")

        now = time.monotonic()
        cutoff = now - self._window_seconds

        with self._lock:
            dq = self._timestamps.get(key)
            if dq is None:
                # First request for this key – always allow.
                self._timestamps[key] = deque([now])
                return True

            # Evict expired timestamps from the front of the deque.
            while dq and dq[0] <= cutoff:
                dq.popleft()

            if len(dq) < self._max_requests:
                dq.append(now)
                return True

            return False
