"""Sliding-window rate limiter.

A `RateLimiter` permits up to `max_requests` calls per key within any
trailing `window_seconds` interval, using a real (continuous) sliding
window rather than fixed time buckets.
"""

from __future__ import annotations

import threading
import time
from collections import deque
from typing import Deque, Dict, Hashable


class RateLimiter:
    """Thread-safe sliding-window rate limiter.

    Each key is limited independently. A request is permitted if, at the
    moment of the call, fewer than ``max_requests`` requests for that key
    have occurred within the trailing ``window_seconds`` interval.
    """

    def __init__(self, max_requests: int, window_seconds: float) -> None:
        # Reject bools and floats explicitly: 'len(...) < 2.5' would
        # silently permit 3 requests, and bool is a subclass of int.
        if isinstance(max_requests, bool) or not isinstance(max_requests, int):
            raise TypeError("max_requests must be an int")
        if max_requests < 0:
            raise ValueError("max_requests must be non-negative")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")

        self._max_requests = max_requests
        self._window = float(window_seconds)
        self._events: Dict[Hashable, Deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: Hashable) -> bool:
        """Return True if a request for ``key`` is permitted right now.

        Records the request timestamp when permitted. Uses a monotonic
        clock so the window is unaffected by wall-clock adjustments.
        """
        with self._lock:
            # Sample the clock inside the lock so appended timestamps are
            # always non-decreasing; the eviction loop relies on order.
            now = time.monotonic()
            cutoff = now - self._window

            timestamps = self._events.get(key)
            if timestamps is None:
                timestamps = deque()

            # Evict timestamps strictly older than the window. Using '<'
            # keeps the trailing window inclusive: an event aged exactly
            # ``window_seconds`` still counts as "within" the window.
            while timestamps and timestamps[0] < cutoff:
                timestamps.popleft()

            allowed = len(timestamps) < self._max_requests
            if allowed:
                timestamps.append(now)

            # Retain the deque only while it holds live events; this bounds
            # memory to keys seen within the last window, even under a
            # churning key space.
            if timestamps:
                self._events[key] = timestamps
            else:
                self._events.pop(key, None)

            return allowed
