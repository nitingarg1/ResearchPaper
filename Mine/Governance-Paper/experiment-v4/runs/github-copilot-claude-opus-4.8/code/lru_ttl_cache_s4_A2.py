"""A least-recently-used (LRU) cache with per-entry time-to-live (TTL) expiry."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional


class LRUCache:
    """An LRU cache where each entry also expires ``ttl_seconds`` after insertion.

    Semantics:
      * ``get(key)`` returns the stored value, or ``None`` if the key is absent
        or expired. Accessing a key marks it as most-recently-used but does NOT
        refresh its TTL (expiry is measured from the last ``put``, not the last
        ``get``).
      * ``put(key, value)`` inserts or updates an entry, refreshing both its TTL
        and its recency. When the number of live entries exceeds ``capacity``,
        the least-recently-used entry is evicted (expired entries are preferred
        for eviction before a live one is dropped).

    Notes:
      * Expiry uses a monotonic clock, so system wall-clock adjustments do not
        affect correctness.
      * All operations are thread-safe.
      * Storing ``None`` as a value is permitted, but ``get`` cannot distinguish
        a stored ``None`` from a miss; both yield ``None``.
    """

    _MISSING = object()  # sentinel distinguishing "absent" from a stored None

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("capacity must be an int")
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if not isinstance(ttl_seconds, (int, float)) or isinstance(ttl_seconds, bool):
            raise TypeError("ttl_seconds must be a number")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")

        self._capacity = capacity
        self._ttl = float(ttl_seconds)
        self._store: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        self._lock = threading.RLock()

    def _now(self) -> float:
        return time.monotonic()

    def _is_expired(self, expires_at: float, now: float) -> bool:
        return now >= expires_at

    def _purge_expired(self, now: float) -> None:
        """Remove all entries whose TTL has elapsed. Caller must hold the lock."""
        expired = [k for k, (_, exp) in self._store.items() if self._is_expired(exp, now)]
        for k in expired:
            del self._store[k]

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for ``key``, or ``None`` if absent or expired."""
        with self._lock:
            entry = self._store.get(key, self._MISSING)
            if entry is self._MISSING:
                return None
            value, expires_at = entry
            if self._is_expired(expires_at, self._now()):
                del self._store[key]
                return None
            self._store.move_to_end(key)  # mark most-recently-used
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update ``key`` with ``value``, refreshing TTL and recency."""
        with self._lock:
            now = self._now()
            expires_at = now + self._ttl

            if key in self._store:
                self._store[key] = (value, expires_at)
                self._store.move_to_end(key)
                return

            self._store[key] = (value, expires_at)
            self._store.move_to_end(key)

            if len(self._store) <= self._capacity:
                return

            # Over capacity: drop dead entries first, then the true LRU if needed.
            self._purge_expired(now)
            while len(self._store) > self._capacity:
                self._store.popitem(last=False)

    def __len__(self) -> int:
        """Number of live (non-expired) entries currently cached."""
        with self._lock:
            self._purge_expired(self._now())
            return len(self._store)

    def __contains__(self, key: Hashable) -> bool:
        with self._lock:
            entry = self._store.get(key, self._MISSING)
            if entry is self._MISSING:
                return False
            if self._is_expired(entry[1], self._now()):
                del self._store[key]
                return False
            return True

    def clear(self) -> None:
        """Remove all entries from the cache."""
        with self._lock:
            self._store.clear()
