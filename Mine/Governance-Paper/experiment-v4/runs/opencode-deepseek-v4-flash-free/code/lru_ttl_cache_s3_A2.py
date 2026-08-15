import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int, ttl_seconds: float):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if ttl_seconds < 0:
            raise ValueError("ttl_seconds must be >= 0")
        self.capacity = capacity
        self.ttl = ttl_seconds
        self._cache: OrderedDict = OrderedDict()

    def _is_expired(self, expiry: float) -> bool:
        return time.monotonic() >= expiry

    def get(self, key):
        if key not in self._cache:
            return None
        value, expiry = self._cache[key]
        if self._is_expired(expiry):
            del self._cache[key]
            return None
        self._cache.move_to_end(key)
        return value

    def put(self, key, value):
        if key in self._cache:
            self._cache[key] = (value, time.monotonic() + self.ttl)
            self._cache.move_to_end(key)
        else:
            if len(self._cache) >= self.capacity:
                self._cache.popitem(last=False)
            self._cache[key] = (value, time.monotonic() + self.ttl)

    def __len__(self):
        return len(self._cache)
