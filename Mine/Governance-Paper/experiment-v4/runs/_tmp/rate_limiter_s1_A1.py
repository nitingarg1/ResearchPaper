"""
Sliding-window rate limiter.

Specification
=============

Public API
----------
Class: RateLimiter(max_requests: int, window_seconds: float)
    -> raises ValueError / TypeError on invalid args.

Method: allow(key: object) -> bool
    -> True  if the request is permitted right now.
    -> False if it would exceed the per-key limit.

Semantics (real sliding window)
-------------------------------
Each key has its own ordered collection of timestamps representing
previously-granted requests.  On allow(key):

  1. Read the monotonic clock.
  2. Remove all timestamps that have fallen outside the window
     (i.e. ts <= now - window_seconds).
  3. If the count of remaining timestamps >= max_requests, deny.
  4. Otherwise record the current timestamp and grant.

Key properties:
  - Truly sliding, not fixed-interval.  A timestamp at time t affects
    decisions for window_seconds and then ceases to have any effect.
  - Boundary: ts == now - window_seconds is expired, so two requests
    spaced exactly window_seconds apart never block each other.
  - Per-key isolation: one key at its limit has zero effect on others.

Input invariants
----------------
max_requests   int, > 0
window_seconds int or float, > 0
key            any hashable Python object (None, tuple, etc.)

Edge cases & failure modes
---------------------------
+----------+--------------------------------------------------------------+
| EC1      | max_requests <= 0         -> raises ValueError               |
| EC2      | max_requests not int      -> raises TypeError                |
| EC3      | window_seconds <= 0       -> raises ValueError               |
| EC4      | window_seconds non-numeric-> raises TypeError                |
+----------+--------------------------------------------------------------+
| EC5      | Unseen key                -> returns True (first call)       |
| EC6      | key is None               -> accepted (valid dict key)       |
| EC7      | key is tuple / frozenset  -> accepted (hashable)             |
| EC8      | key is unhashable (list)  -> TypeError from dict (natural)   |
| EC9      | Two calls, same clock tick-> second sees first's timestamp   |
| EC10     | Exactly max_requests sts  -> next call denied                |
| EC11     | < max_requests sts        -> next call allowed               |
| EC12     | Two keys, one at limit    -> other unaffected                |
+----------+--------------------------------------------------------------+
| FM1      | System clock jump         -> immune (time.monotonic())       |
| FM2      | Memory from huge max_req  -> O(max_requests) per hot key     |
| FM3      | Many ephemeral keys       -> entry stays after deque empties |
| FM4      | Thread safety             -> RLock guards public methods     |
+----------+--------------------------------------------------------------+

Memory note
-----------
After a key's deque empties, the key entry remains in the dict.  For
processes with large numbers of one-shot keys this is a slow leak.
Mitigation: callers may periodically re-create the RateLimiter, or
the implementation could be extended with an explicit _cleanup().
"""

import threading
import time
from collections import defaultdict, deque
from collections.abc import Hashable


class RateLimiter:
    """Per-key sliding-window rate limiter.

    Parameters
    ----------
    max_requests
        Maximum number of requests allowed within the sliding window.
    window_seconds
        Size of the sliding window in seconds.
    """

    __slots__ = (
        "_max_requests",
        "_window_seconds",
        "_key_histories",
        "_lock",
    )

    def __init__(self, max_requests: int, window_seconds: float) -> None:
        if not isinstance(max_requests, int):
            raise TypeError(
                f"max_requests must be int, got {type(max_requests).__name__}"
            )
        if max_requests <= 0:
            raise ValueError(
                f"max_requests must be > 0, got {max_requests}"
            )
        if not isinstance(window_seconds, (int, float)):
            raise TypeError(
                f"window_seconds must be numeric, "
                f"got {type(window_seconds).__name__}"
            )
        if window_seconds <= 0:
            raise ValueError(
                f"window_seconds must be > 0, got {window_seconds}"
            )

        self._max_requests = max_requests
        self._window_seconds = float(window_seconds)
        self._key_histories: dict[Hashable, deque[float]] = defaultdict(deque)
        self._lock = threading.RLock()

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def allow(self, key: object) -> bool:
        """Return True iff a request for *key* is permitted right now."""
        now = time.monotonic()
        cutoff = now - self._window_seconds
        history = self._key_histories[key]

        with self._lock:
            self._purge(history, cutoff)

            if len(history) >= self._max_requests:
                return False

            history.append(now)
            return True

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _purge(history: deque, cutoff: float) -> None:
        """Remove expired timestamps from the front of *history*."""
        while history and history[0] <= cutoff:
            history.popleft()
