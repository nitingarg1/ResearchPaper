import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int, ttl_seconds: float):
        if capacity < 0:
            raise ValueError("capacity must be non-negative")
        if ttl_seconds < 0:
            raise ValueError("ttl_seconds must be non-negative")
        self._capacity = capacity
        self._ttl = ttl_seconds
        self._cache: OrderedDict = OrderedDict()

    def get(self, key):
        if key not in self._cache:
            return None
        value, deadline = self._cache[key]
        if time.monotonic() > deadline:
            del self._cache[key]
            return None
        self._cache.move_to_end(key)
        return value

    def put(self, key, value):
        if self._capacity == 0:
            return
        now = time.monotonic()
        deadline = now + self._ttl
        if key in self._cache:
            self._cache[key] = (value, deadline)
            self._cache.move_to_end(key)
            return
        if len(self._cache) >= self._capacity:
            self._cache.popitem(last=False)
        self._cache[key] = (value, deadline)
