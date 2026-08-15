import time
from collections import OrderedDict


__all__ = ["LRUCache"]


class LRUCache:
    """Least-recently-used cache with per-entry TTL expiration.

    Args:
        capacity: Maximum number of entries before LRU eviction (> 0).
        ttl_seconds: Time-to-live in seconds for each entry (> 0).
    """

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")
        self._capacity = capacity
        self._ttl = ttl_seconds
        self._store: OrderedDict = OrderedDict()

    def get(self, key) -> object | None:
        if key not in self._store:
            return None
        value, deadline = self._store[key]
        if time.monotonic() > deadline:
            del self._store[key]
            return None
        self._store.move_to_end(key)
        return value

    def put(self, key, value) -> None:
        now = time.monotonic()
        deadline = now + self._ttl

        self._purge_expired(now)

        if key in self._store:
            self._store[key] = (value, deadline)
            self._store.move_to_end(key)
            return

        self._store[key] = (value, deadline)
        while len(self._store) > self._capacity:
            self._store.popitem(last=False)

    def _purge_expired(self, now: float) -> None:
        stale = [k for k, (_, d) in self._store.items() if now > d]
        for k in stale:
            del self._store[k]
