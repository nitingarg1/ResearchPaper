import time
from collections import OrderedDict


class LRUCache:
    """Least-recently-used cache with per-entry TTL expiration.

    Not thread-safe.  Keys must be hashable.
    """

    def __init__(self, capacity: int, ttl_seconds: int | float):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")
        self.capacity = capacity
        self.ttl_seconds = ttl_seconds
        self._store: OrderedDict = OrderedDict()
        self._deadline: dict = {}

    def _dead(self, key: object) -> bool:
        return time.monotonic() > self._deadline.get(key, 0)

    def _purge(self) -> None:
        now = time.monotonic()
        stale = [k for k, d in self._deadline.items() if now > d]
        for k in stale:
            del self._store[k]
            del self._deadline[k]

    def get(self, key: object):
        if key not in self._store:
            return None
        if self._dead(key):
            del self._store[key]
            del self._deadline[key]
            return None
        self._store.move_to_end(key)
        return self._store[key]

    def put(self, key: object, value: object) -> None:
        if key in self._store:
            self._store.move_to_end(key)
        else:
            self._purge()
            if len(self._store) >= self.capacity:
                oldest, _ = self._store.popitem(last=False)
                del self._deadline[oldest]
        self._store[key] = value
        self._deadline[key] = time.monotonic() + self.ttl_seconds
