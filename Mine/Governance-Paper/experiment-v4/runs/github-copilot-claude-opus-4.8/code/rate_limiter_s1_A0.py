"""Sliding-window rate limiter.

A thread-safe, in-memory rate limiter using a true sliding time window.
Each key is limited independently: at most ``max_requests`` are permitted
within any rolling window of ``window_seconds`` seconds.

Example
-------
>>> limiter = RateLimiter(max_requests=5, window_seconds=1.0)
>>> limiter.allow("user-42")
True
"""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from typing import Callable, Deque, Dict, Hashable


class RateLimiter:
    """Sliding-window rate limiter.

    Permits up to ``max_requests`` calls per key within any rolling window
    of ``window_seconds``. Distinct keys are tracked independently.

    Parameters
    ----------
    max_requests:
        Maximum number of requests allowed per key within the window.
        Must be a positive integer.
    window_seconds:
        Length of the sliding window in seconds. Must be a positive number.
    time_func:
        Callable returning the current time in seconds. Defaults to
        :func:`time.monotonic`, which is immune to wall-clock adjustments.
        Injectable for testing.

    Notes
    -----
    This implementation is thread-safe. It keeps per-key timestamps of
    recent permitted requests and evicts any that fall outside the window
    on each call, so the window slides continuously rather than resetting
    in fixed buckets.
    """

    __slots__ = ("_max_requests", "_window", "_time", "_events", "_lock")

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
        time_func: Callable[[], float] = time.monotonic,
    ) -> None:
        if not isinstance(max_requests, int) or isinstance(max_requests, bool):
            raise TypeError("max_requests must be an int")
        if max_requests <= 0:
            raise ValueError("max_requests must be a positive integer")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be a positive number")

        self._max_requests: int = max_requests
        self._window: float = float(window_seconds)
        self._time: Callable[[], float] = time_func
        self._events: Dict[Hashable, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: Hashable) -> bool:
        """Return ``True`` if a request for ``key`` is permitted right now.

        If permitted, the request is recorded against the window. If the
        limit is exceeded, returns ``False`` and records nothing.

        Parameters
        ----------
        key:
            Any hashable identifier (user id, IP, API token, ...). Each
            distinct key is rate-limited independently.

        Returns
        -------
        bool
            ``True`` if the request is within the limit, ``False`` otherwise.
        """
        now = self._time()
        cutoff = now - self._window

        with self._lock:
            timestamps = self._events[key]

            # Slide the window: drop timestamps older than the window.
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= self._max_requests:
                # Keep the map tidy if this key has gone idle/empty.
                if not timestamps:
                    del self._events[key]
                return False

            timestamps.append(now)
            return True

    def reset(self, key: Hashable | None = None) -> None:
        """Clear recorded history.

        Parameters
        ----------
        key:
            If provided, clears history for that key only. If ``None``,
            clears history for all keys.
        """
        with self._lock:
            if key is None:
                self._events.clear()
            else:
                self._events.pop(key, None)
