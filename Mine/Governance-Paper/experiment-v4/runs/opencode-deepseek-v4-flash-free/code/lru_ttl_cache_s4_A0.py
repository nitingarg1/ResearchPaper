import time
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int, ttl_seconds: int):
        self.capacity = capacity
        self.ttl = ttl_seconds
        self._cache = OrderedDict()

    def _is_expired(self, key) -> bool:
        return time.time() - self._cache[key][1] > self.ttl

    def _evict_expired(self):
        now = time.time()
        while self._cache:
            _, (_, ts) = next(iter(self._cache.items()))
            if now - ts > self.ttl:
                self._cache.popitem(last=False)
            else:
                break

    def get(self, key):
        if key not in self._cache:
            return None
        if self._is_expired(key):
            del self._cache[key]
            return None
        self._cache.move_to_end(key)
        return self._cache[key][0]

    def put(self, key, value):
        if key in self._cache:
            del self._cache[key]
        self._cache[key] = (value, time.time())
        if len(self._cache) > self.capacity:
            self._evict_expired()
        while len(self._cache) > self.capacity:
            self._cache.popitem(last=False)
