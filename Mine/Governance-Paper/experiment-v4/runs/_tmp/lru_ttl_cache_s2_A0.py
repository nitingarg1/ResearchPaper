import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int, ttl_seconds: int):
        self.capacity = capacity
        self.ttl = ttl_seconds
        self._cache: OrderedDict[str, tuple[object, float]] = OrderedDict()

    def get(self, key: str) -> object | None:
        if key not in self._cache:
            return None
        value, expiry = self._cache[key]
        if time.monotonic() > expiry:
            del self._cache[key]
            return None
        self._cache.move_to_end(key)
        return value

    def put(self, key: str, value: object) -> None:
        expiry = time.monotonic() + self.ttl
        if key in self._cache:
            self._cache[key] = (value, expiry)
            self._cache.move_to_end(key)
            return
        if len(self._cache) >= self.capacity:
            self._cache.popitem(last=False)
        self._cache[key] = (value, expiry)
