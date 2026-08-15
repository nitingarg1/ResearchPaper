"""LRU cache with per-entry time-to-live (TTL) expiration.

This module provides a single class, :class:`LRUCache`, implementing a
least-recently-used cache where every stored entry also expires after a
configurable number of seconds.

Semantics
---------
- ``get(key)`` returns the stored value, or ``None`` if the key is absent or
  its entry has expired. A successful ``get`` marks the entry as the most
  recently used.
- ``put(key, value)`` inserts or updates an entry, marks it most recently
  used, and refreshes its expiration. If inserting a new key causes the cache
  to exceed ``capacity``, the least recently used entry is evicted.
- Expired entries are treated as absent and are purged lazily on access.

Notes
-----
- ``ttl_seconds`` may be ``None`` to disable expiration (entries never expire
  due to time and behave as a pure LRU cache).
- A monotonic clock is used internally so the cache is immune to wall-clock
  adjustments. ``ttl_seconds`` is still expressed in seconds.
- The implementation is **not** thread-safe; guard access with your own lock
  if shared across threads.
"""

from __future__ import annotations

import time
from collections import OrderedDict
from typing import Any, Hashable, Optional

__all__ = ["LRUCache"]


class LRUCache:
    """A least-recently-used cache with per-entry TTL expiration.

    Parameters
    ----------
    capacity:
        Maximum number of entries the cache may hold. Must be a positive
        integer.
    ttl_seconds:
        Number of seconds after which an entry expires, measured from the time
        it was last written via :meth:`put`. Must be a positive number, or
        ``None`` to disable time-based expiration.
    """

    def __init__(self, capacity: int, ttl_seconds: Optional[float]) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("capacity must be an int")
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if ttl_seconds is not None:
            if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)):
                raise TypeError("ttl_seconds must be a number or None")
            if ttl_seconds <= 0:
                raise ValueError("ttl_seconds must be positive or None")

        self._capacity: int = capacity
        self._ttl: Optional[float] = float(ttl_seconds) if ttl_seconds is not None else None
        # Maps key -> (value, expires_at). Ordered from LRU (front) to MRU (back).
        self._store: "OrderedDict[Hashable, tuple[Any, Optional[float]]]" = OrderedDict()

    @staticmethod
    def _now() -> float:
        """Return the current value of the monotonic clock, in seconds."""
        return time.monotonic()

    def _is_expired(self, expires_at: Optional[float], now: float) -> bool:
        """Return ``True`` if an entry with ``expires_at`` has expired."""
        return expires_at is not None and now >= expires_at

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for ``key``, or ``None`` if absent or expired.

        On a hit, the entry is marked as most recently used. On encountering an
        expired entry, it is purged and ``None`` is returned.
        """
        entry = self._store.get(key)
        if entry is None:
            return None

        value, expires_at = entry
        if self._is_expired(expires_at, self._now()):
            # Lazily purge the expired entry.
            del self._store[key]
            return None

        # Mark as most recently used.
        self._store.move_to_end(key, last=True)
        return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update ``key`` with ``value``, refreshing its TTL.

        The entry becomes the most recently used. If a new key pushes the cache
        beyond its capacity, the least recently used entry is evicted.
        """
        expires_at = None if self._ttl is None else self._now() + self._ttl

        if key in self._store:
            # Update existing entry and mark most recently used.
            self._store[key] = (value, expires_at)
            self._store.move_to_end(key, last=True)
            return

        self._store[key] = (value, expires_at)
        if len(self._store) > self._capacity:
            self._evict_one()

    def _evict_one(self) -> None:
        """Evict a single entry, preferring expired entries, else the LRU one."""
        now = self._now()
        # Prefer to evict an already-expired entry if one exists.
        for existing_key, (_, expires_at) in self._store.items():
            if self._is_expired(expires_at, now):
                del self._store[existing_key]
                return
        # Otherwise evict the least recently used entry (front of the order).
        self._store.popitem(last=False)

    def __contains__(self, key: Hashable) -> bool:
        """Return ``True`` if ``key`` is present and not expired (no LRU update)."""
        entry = self._store.get(key)
        if entry is None:
            return False
        _, expires_at = entry
        if self._is_expired(expires_at, self._now()):
            del self._store[key]
            return False
        return True

    def __len__(self) -> int:
        """Return the number of live (non-expired) entries, purging expired ones."""
        now = self._now()
        expired = [k for k, (_, exp) in self._store.items() if self._is_expired(exp, now)]
        for k in expired:
            del self._store[k]
        return len(self._store)

    def __repr__(self) -> str:
        ttl = "None" if self._ttl is None else f"{self._ttl:g}"
        return f"{type(self).__name__}(capacity={self._capacity}, ttl_seconds={ttl}, size={len(self._store)})"
