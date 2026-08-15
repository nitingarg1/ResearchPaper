"""
Module: lru_cache

Provides LRUCache, a fixed-capacity cache that evicts the least-recently-used
entry when full and invalidates entries after a configurable time-to-live (TTL).

Specification
=============

Inputs
------
- cache = LRUCache(capacity: int, ttl_seconds: float)
    capacity     — maximum number of entries (must be a positive integer).
    ttl_seconds  — seconds each entry lives (must be a positive int or float);
                   measured from insertion time or the most recent put().

- cache.get(key) -> value | None
    key  — any hashable object.

- cache.put(key, value) -> None
    key    — any hashable object.
    value  — any Python object.

Outputs
-------
- get() returns the stored value if the key exists and has not expired.
  Returns None if the key is absent or expired (the expired entry is removed
  from the cache so a subsequent get() sees a clean miss).

- put() returns None.  Stores the key-value pair and resets the TTL clock for
  that entry.  If the key already exists the value is *replaced*, the TTL
  restarts, and the entry is promoted to most-recently-used.

Edge cases / failure modes
--------------------------
1. capacity ≤ 0 or not an int           → ValueError on __init__.
2. ttl_seconds ≤ 0 or not a number      → ValueError on __init__.
3. get(missing_key)                      → None.
4. get(expired_key)                      → None  (entry silently removed).
5. put(existing_key)                     → updates value, resets TTL,
                                           promotes to MRU.
6. put(new_key) when full                → evicts LRU entry, then inserts
                                           the new entry as MRU.
7. put(new_key) under capacity           → inserts as MRU.
8. Capacity counts all entries,
   including expired ones that have not
   yet been cleaned via get/put.
   A future put() at capacity will evict
   whatever entry is LRU (which may be   → stale entries are naturally
   expired).                              drained over time.
9. TTL is measured with                   → immune to system clock changes.
   time.monotonic().

Design
------
- Internally uses an OrderedDict[str | hashable, tuple[Any, float]].
  The OrderedDict preserves insertion order (LRU at front, MRU at back).
- get() calls move_to_end() on hit → O(1).
- put() of existing key calls move_to_end() → O(1).
- put() of new key at capacity calls popitem(last=False) → O(1).
- TTL is stored as an absolute monotonic expiry timestamp.
  Checked only on get() to avoid sweeping the whole cache.
"""

import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int, ttl_seconds: float):
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if not isinstance(ttl_seconds, (int, float)) or ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be a positive number")

        self._capacity = capacity
        self._ttl = ttl_seconds
        self._store: OrderedDict = OrderedDict()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get(self, key):
        if key not in self._store:
            return None

        value, expiry = self._store[key]

        if time.monotonic() > expiry:
            del self._store[key]
            return None

        self._store.move_to_end(key)
        return value

    def put(self, key, value) -> None:
        now = time.monotonic()

        if key in self._store:
            self._store[key] = (value, now + self._ttl)
            self._store.move_to_end(key)
            return

        if len(self._store) >= self._capacity:
            self._store.popitem(last=False)

        self._store[key] = (value, now + self._ttl)

    # ------------------------------------------------------------------
    # Convenience helpers (not required by spec, useful for testing)
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._store)

    def __contains__(self, key) -> bool:
        return self.get(key) is not None
