"""Thread-safe LRU cache with per-entry TTL expiration."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional


class LRUCache:
    """A least-recently-used cache where entries also expire after a TTL.

    An entry is removed when either:
      * it has not been accessed recently enough and the cache is over
        capacity (LRU eviction), or
      * its time-to-live has elapsed (TTL expiration).

    Expired entries are treated as absent: a ``get`` on an expired key
    returns ``None``, purges the entry, and does not refresh recency.

    Recency is updated on every successful ``get`` and on every ``put``.
    All operations are O(1) amortized and protected by an internal lock,
    making the cache safe for concurrent use.
    """

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("capacity must be an int")
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if not isinstance(ttl_seconds, (int, float)) or isinstance(ttl_seconds, bool):
            raise TypeError("ttl_seconds must be a number")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be > 0")

        self._capacity: int = capacity
        self._ttl: float = float(ttl_seconds)
        # key -> (value, expiry_deadline_monotonic)
        self._data: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        self._lock = threading.Lock()

    @staticmethod
    def _now() -> float:
        # Monotonic clock: immune to wall-clock jumps (NTP, DST, manual set).
        return time.monotonic()

    def _is_expired(self, deadline: float, now: float) -> bool:
        return now >= deadline

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for ``key``, or ``None`` if missing or expired.

        A successful hit marks the key as most-recently-used. An expired
        entry is removed and treated as a miss.
        """
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return None
            value, deadline = entry
            if self._is_expired(deadline, self._now()):
                # Stale: purge and report miss without refreshing recency.
                del self._data[key]
                return None
            # Fresh hit: bump to most-recently-used.
            self._data.move_to_end(key, last=True)
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update ``key`` with ``value``, refreshing its TTL.

        Marks the key as most-recently-used. If inserting a new key pushes
        the cache over capacity, the least-recently-used entry is evicted;
        expired entries are reclaimed first so fresh data is preserved.
        """
        with self._lock:
            now = self._now()
            deadline = now + self._ttl

            if key in self._data:
                # Update in place; size unchanged, no eviction needed.
                self._data[key] = (value, deadline)
                self._data.move_to_end(key, last=True)
                return

            self._data[key] = (value, deadline)
            self._data.move_to_end(key, last=True)

            if len(self._data) <= self._capacity:
                return

            # Over capacity: prefer reclaiming an expired entry over
            # evicting a live one. Scan from least- to most-recently-used.
            for k, (_v, d) in list(self._data.items()):
                if k == key:
                    continue
                if self._is_expired(d, now):
                    del self._data[k]
                    if len(self._data) <= self._capacity:
                        return
            # No expired entry reclaimed enough room: evict true LRU.
            if len(self._data) > self._capacity:
                self._data.popitem(last=False)

    def __len__(self) -> int:
        """Number of stored entries, including any not-yet-purged expired ones."""
        with self._lock:
            return len(self._data)

    def __contains__(self, key: Hashable) -> bool:
        """Membership test that respects expiration and purges stale entries."""
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return False
            if self._is_expired(entry[1], self._now()):
                del self._data[key]
                return False
            return True
