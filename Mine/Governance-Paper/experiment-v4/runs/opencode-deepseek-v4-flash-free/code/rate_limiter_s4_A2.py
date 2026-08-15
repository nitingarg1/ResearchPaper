import time
from collections import OrderedDict
from threading import Lock


class RateLimiter:
    """Sliding-window rate limiter with independent per-key limits."""

    def __init__(self, max_requests: int, window_seconds: float):
        if max_requests < 1:
            raise ValueError("max_requests must be >= 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self._max = max_requests
        self._window = window_seconds
        self._buckets: dict[str, OrderedDict[float, None]] = {}
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        cutoff = now - self._window
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = OrderedDict()
                self._buckets[key] = bucket
            # prune expired timestamps from the front of the ordered dict
            while bucket:
                ts, _ = next(iter(bucket.items()))
                if ts < cutoff:
                    bucket.popitem(last=False)
                else:
                    break
            if len(bucket) >= self._max:
                return False
            bucket[now] = None
            return True
