import time
import threading
from collections import defaultdict


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        if max_requests < 0:
            raise ValueError("max_requests must be non-negative")
        if window_seconds < 0:
            raise ValueError("window_seconds must be non-negative")
        self._max = max_requests
        self._window = window_seconds
        self._lock = threading.Lock()
        self._buckets: dict[str, list[float]] = defaultdict(list)

    def allow(self, key: str) -> bool:
        if self._max == 0:
            return False

        now = time.monotonic()
        cutoff = now - self._window

        with self._lock:
            timestamps = self._buckets[key]
            # prune outdated timestamps in-place
            while timestamps and timestamps[0] <= cutoff:
                timestamps.pop(0)

            if len(timestamps) >= self._max:
                return False

            timestamps.append(now)
            return True
