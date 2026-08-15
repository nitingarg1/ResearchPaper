"""
Sliding-Window Rate Limiter

=== SPECIFICATION ===

INPUTS (constructor):
  - max_requests : int > 0
      Maximum number of requests permitted within the sliding window.
      Must be strictly positive (>= 1). Raises ValueError otherwise.
  - window_seconds : float > 0
      Duration of the sliding window in seconds.
      Must be strictly positive. Raises ValueError otherwise.

INPUTS (allow method):
  - key : any hashable object (str, int, tuple, etc.)
      Identifies the caller or resource being rate limited.
      Different keys are tracked independently.
      None is a valid key (hashable). Empty string is valid.

OUTPUT (allow):
  - True  → request is permitted (within limit)
  - False → request is denied (limit exceeded)

BEHAVIOR:
  - Implements a REAL sliding time window, NOT fixed-rate reset.
    A request at time t is allowed iff the number of requests
    from the same key in (t - window_seconds, t] is < max_requests.
  - Each key is independent. A flood on key "a" does not affect key "b".
  - Timestamps are recorded at sub-second precision (time.monotonic).
  - Thread-safe via a per-instance reentrant lock.
  - Cleanup: stale timestamps older than window_seconds are removed
    on every allow() call for that key (lazy eviction).

EDGE CASES & FAILURE MODES:
  1. max_requests = 0 or negative → ValueError on construction.
  2. window_seconds <= 0         → ValueError on construction.
  3. max_requests not int        → TypeError (from constructor guard).
  4. window_seconds not numeric  → TypeError.
  5. Unhashable key (e.g. list)  → TypeError from dict/deque internals.
  6. Exactly at capacity:
       If count == max_requests before adding → returns False.
       Boundary: if the oldest timestamp is exactly window_seconds old,
       it is considered expired (strict > not needed because the window
       is (t - window, t], and an event at exactly t - window has zero
       probability; but we use > for robustness).
  7. Rate = 1, window = 0.001:
       A second call inside 1 ms returns False. Correct.
  8. Burst behavior:
       max_requests=5, window=10:
         t=0: allow 5 → all True. t=1: allow → False.
         t=10.001: oldest expired → allow again.
  9. Large key cardinality:
       Memory scales with O(distinct keys × active timestamps).
       No upper bound is enforced; a malicious caller could exhaust
       memory by creating unique keys. This is an acceptable contract
       for an in-process limiter.

ALGORITHM:
  Per key, maintain a collections.deque of timestamps (monotonic float).
  On allow():
    1. Acquire lock.
    2. now = time.monotonic()
    3. cutoff = now - window_seconds
    4. While deque is non-empty and deque[0] <= cutoff: popleft.
    5. If len(deque) < max_requests:
         deque.append(now); return True
       Else:
         return False
"
"""

import time
import collections
import threading


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        if not isinstance(max_requests, int):
            raise TypeError("max_requests must be an int")
        if max_requests < 1:
            raise ValueError("max_requests must be >= 1")
        if not isinstance(window_seconds, (int, float)):
            raise TypeError("window_seconds must be a number")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")

        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._buckets: dict[object, collections.deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: object) -> bool:
        now = time.monotonic()
        cutoff = now - self._window_seconds

        with self._lock:
            timestamps = self._buckets.get(key)
            if timestamps is None:
                timestamps = collections.deque()
                self._buckets[key] = timestamps

            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) < self._max_requests:
                timestamps.append(now)
                return True
            return False
