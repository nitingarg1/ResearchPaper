"""
LRUCache — least-recently-used cache with time-to-live expiration.

Specification
=============

Class: LRUCache
    __init__(self, capacity: int, ttl_seconds: float)

    get(key) -> value | None
    put(key, value) -> None

Inputs
------
- key: any hashable object
- value: any Python object
- capacity: int > 0  (positive integer)
- ttl_seconds: float (seconds until each entry expires; may be 0 or negative)

Outputs
-------
- get: the stored value if the key is present and not expired; None otherwise.
- put: None.

Ordering rules (LRU)
--------------------
- An entry is "most recently used" after:
    a) it is inserted via put
    b) it is accessed via get (returned, not expired)
    c) its value is overwritten via put with the same key
- When a put would cause the cache to exceed capacity, the *least recently
  used* entry (by the above definition) is evicted.  Order of eviction is
  access-order, not insertion-order, and not TTL-order.

TTL rules (expiration)
----------------------
- Each entry carries an expiry timestamp set at put/write time + ttl_seconds.
  get does NOT reset the TTL — only put does.
- get returns None (and removes the entry) if the current time exceeds the
  entry's expiry timestamp.
- put with an existing key resets the TTL of that entry.
- put with a new key sets the TTL from the current time.

Overlap of LRU and TTL
----------------------
- An expired entry is treated as absent: get returns None, put treats it as
  a new insertion (removes the dead entry first).
- When capacity is full and put inserts a new key, the *access-order* LRU
  entry is evicted, regardless of whether that entry is expired.  (Lazy
  expiration means expired entries may remain in cache and consume capacity.)
- get moves the entry to the MRU position but does NOT reset its TTL.
  Only put resets the TTL.

Edge cases & failure modes
--------------------------
1. capacity <= 0 → raise ValueError.
2. ttl_seconds <= 0 → entries are functionally expired immediately after
   insertion.  get always returns None; put still records the entry (it
   will be cleaned up on the next access).
3. capacity == 1 → each put of a new key evicts the sole existing entry
   (regardless of TTL).
4. get on empty cache → returns None.
5. get on expired key → returns None; the expired entry is removed.
6. put with existing (non-expired) key → updates value, resets TTL, moves
   to MRU position.  Capacity is unchanged (no eviction).
7. put with existing (expired) key → removes the dead entry, then inserts
   anew (may trigger LRU eviction of another entry if at capacity).
8. Stored value of None → the public API cannot distinguish "stored None"
   from "missing/expired".  This is an accepted limitation of the
   specification (get returns None for both cases).
9. Non-hashable key → TypeError propagates from dict internals.
10. Thread safety → NOT provided.  Single-threaded use only.

Implementation notes
--------------------
- Backed by collections.OrderedDict for O(1) get/put/move_to_end/popitem.
- Expiry stored alongside the value as a tuple (value, expiry_timestamp).
- Expiration is lazy — only checked on get() and put().  No background
  sweep.
- A module-level _SENTINEL disambiguates "key absent" from "value is None"
  internally, but the public interface collapses both to None.
"""

from __future__ import annotations

import time
from collections import OrderedDict

_SENTINEL = object()


class LRUCache:
    """Least-recently-used cache with time-to-live expiration."""

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if capacity <= 0:
            raise ValueError(f"capacity must be positive, got {capacity}")
        self._capacity = capacity
        self._ttl = ttl_seconds
        self._cache: OrderedDict = OrderedDict()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _expiry(self, key: object) -> float:
        """Return the absolute expiry timestamp for *key*.

        Precondition: key exists in self._cache.
        """
        return self._cache[key][1]

    def _is_expired(self, key: object) -> bool:
        """Return True iff *key*'s TTL has elapsed."""
        return time.time() > self._expiry(key)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get(self, key: object) -> object | None:
        """Return the value for *key* or None if missing / expired."""
        entry = self._cache.get(key, _SENTINEL)
        if entry is _SENTINEL:
            return None

        value, expiry = entry
        if time.time() > expiry:
            del self._cache[key]
            return None

        self._cache.move_to_end(key)
        return value

    def put(self, key: object, value: object) -> None:
        """Insert *key* → *value*, resetting its TTL.

        Evicts the LRU entry if the cache is at capacity (after removing
        any stale entry for the same key).
        """
        # ---- key already in cache -------------------------------------------
        if key in self._cache:
            if self._is_expired(key):
                del self._cache[key]
                # fall through to insertion path below
            else:
                self._cache[key] = (value, time.time() + self._ttl)
                self._cache.move_to_end(key)
                return

        # ---- capacity check (evict LRU) ------------------------------------
        if len(self._cache) >= self._capacity:
            self._cache.popitem(last=False)  # evicts the first (LRU) item

        # ---- insert (or re-insert after expiration) ------------------------
        self._cache[key] = (value, time.time() + self._ttl)
        # OrderedDict implicitly appends new keys at the end (MRU position).
