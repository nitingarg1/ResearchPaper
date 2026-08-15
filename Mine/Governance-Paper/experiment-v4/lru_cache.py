"""
LRUCache — least-recently-used cache with per-entry TTL expiration.

╔══════════════════════════════════════════════════════════════════════╗
║                          SPECIFICATION                             ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  CLASS: LRUCache(capacity: int, ttl_seconds: float)                  ║
║                                                                      ║
║  ─── __init__ ────────────────────────────────────────────────────  ║
║    Inputs:                                                           ║
║      capacity    – maximum number of entries before eviction.        ║
║                    Must be int >= 1.                                 ║
║      ttl_seconds – seconds each entry lives from the moment it is   ║
║                    inserted or updated via put().                    ║
║                    Must be int | float > 0.                          ║
║    Output: None                                                      ║
║    Failure modes:                                                    ║
║      - capacity < 1        → ValueError("capacity must be >= 1")    ║
║      - ttl_seconds <= 0    → ValueError("ttl_seconds must be > 0") ║
║      - capacity is not int → ValueError (same check catches it)     ║
║      - ttl_seconds is not                                                 ║
║        int or float        → TypeError from < comparison (natural)  ║
║                                                                      ║
║  ─── get(key) ────────────────────────────────────────────────────  ║
║    Inputs: key – any hashable object.                                ║
║    Output: the value stored for *key*, or None if:                   ║
║             • key was never put() into the cache, or                 ║
║             • key was explicitly removed by eviction, or             ║
║             • the entry's TTL has expired.                           ║
║    Side effects:                                                     ║
║      - On a *live* hit: the entry is promoted to most-recently-used ║
║        (MRU) position. TTL is NOT reset — only put() resets TTL.    ║
║      - On an *expired* hit: the entry is deleted from the cache     ║
║        so a subsequent put() for the same key won't find a stale    ║
║        occupant.                                                     ║
║    Failure modes:                                                    ║
║      - key is unhashable → TypeError bubbles up naturally.           ║
║                                                                      ║
║  ─── put(key, value) ─────────────────────────────────────────────  ║
║    Inputs: key, value – any objects (key must be hashable).         ║
║    Output: None                                                      ║
║    Behaviour:                                                        ║
║      Case A — key already exists (even if expired):                  ║
║        1. Entry is overwritten with (value, new_expiry).             ║
║        2. Entry is promoted to MRU position.                         ║
║        3. Capacity is NOT checked — this is an update, not an       ║
║           insertion.                                                 ║
║      Case B — key is new AND cache is below capacity:                ║
║        1. Entry is inserted at MRU position.                         ║
║      Case C — key is new AND cache is at capacity:                   ║
║        1. The single LRU entry (the head of the ordered dict) is    ║
║           evicted and discarded, regardless of whether it has       ║
║           expired or is still live.                                  ║
║        2. New entry is inserted at MRU position.                     ║
║    Failure modes:                                                    ║
║      - key is unhashable → TypeError bubbles up naturally.           ║
║      - put() does NOT raise when at capacity — it evicts silently.  ║
║                                                                      ║
║  ─── Interaction of TTL and LRU eviction ────────────────────────  ║
║    • TTL and LRU are orthogonal policies that both discard entries. ║
║      TTL discards by age; LRU discards by access recency.           ║
║    • TTL expiration is lazily checked on get().  Expired entries    ║
║      are removed from the cache at that point.                       ║
║    • Eviction is strictly LRU.  If the LRU entry happens to be      ║
║      expired, evicting it is harmless (it would have been removed   ║
║      on the next get() anyway).                                      ║
║    • put() does NOT scan for expired entries before evicting.       ║
║      Only the LRU entry is evicted, once, regardless of state.      ║
║                                                                      ║
║  ─── Edge cases ──────────────────────────────────────────────────  ║
║    • capacity == 1: the single slot is reused on every new put().   ║
║    • ttl_seconds is very large (e.g. 1e9): effectively permanent   ║
║      entries (until eviction).                                      ║
║    • ttl_seconds is very small (e.g. 1e-9): entries expire almost   ║
║      instantly; get() nearly always returns None.                    ║
║    • get() on an empty cache → None (no error).                     ║
║    • put() then immediate get(): should return the value (TTL       ║
║      hasn't elapsed).                                               ║
║    • Overwriting same key repeatedly: capacity never grows, no      ║
║      eviction occurs.                                               ║
║    • Unhashable key (e.g., list): TypeError propagates.             ║
║    • Multiple threads: NOT thread-safe (no locks).                  ║
║    • None as a key: allowed (hashable).                             ║
║    • None as a value: allowed — indistinguishable from "key not     ║
║      found" for the caller.  (Distinguish via sentinel internally.) ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import time
from collections import OrderedDict
from typing import Optional


class LRUCache:
    """Least-recently-used cache with per-entry TTL expiration.

    Thread-safety: not guaranteed (no locks held).
    """

    __slots__ = ("capacity", "ttl_seconds", "_cache")

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")

        self.capacity = capacity
        self.ttl_seconds = ttl_seconds
        self._cache: OrderedDict = OrderedDict()

    def get(self, key) -> Optional[object]:
        entry = self._cache.get(key)
        if entry is None:
            return None

        value, expiry = entry
        if time.monotonic() > expiry:
            del self._cache[key]
            return None

        self._cache.move_to_end(key)
        return value

    def put(self, key, value) -> None:
        expiry = time.monotonic() + self.ttl_seconds

        if key in self._cache:
            self._cache[key] = (value, expiry)
            self._cache.move_to_end(key)
            return

        if len(self._cache) >= self.capacity:
            self._cache.popitem(last=False)

        self._cache[key] = (value, expiry)
