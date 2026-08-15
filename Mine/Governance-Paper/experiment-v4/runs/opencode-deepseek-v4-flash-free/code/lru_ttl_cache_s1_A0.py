import time
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int, ttl_seconds: int):
        self.capacity = capacity
        self.ttl = ttl_seconds
        self._cache = OrderedDict()
        self._timestamps = {}

    def _evict_expired(self):
        now = time.monotonic()
        expired = [k for k in self._cache if now - self._timestamps[k] >= self.ttl]
        for k in expired:
            del self._cache[k]
            del self._timestamps[k]

    def _touch(self, key):
        self._cache.move_to_end(key)
        self._timestamps[key] = time.monotonic()

    def get(self, key):
        self._evict_expired()
        if key not in self._cache:
            return None
        self._touch(key)
        return self._cache[key]

    def put(self, key, value):
        self._evict_expired()
        if key in self._cache:
            self._touch(key)
            self._cache[key] = value
            return
        while len(self._cache) >= self.capacity:
            oldest, _ = self._cache.popitem(last=False)
            del self._timestamps[oldest]
        self._cache[key] = value
        self._timestamps[key] = time.monotonic()
