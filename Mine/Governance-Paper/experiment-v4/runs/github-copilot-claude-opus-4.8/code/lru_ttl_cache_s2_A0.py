"""Thread-safe LRU cache with per-entry time-to-live (TTL) expiration."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional


class LRUCache:
    """A least-recently-used cache where entries also expire after a TTL.

    Each entry tracks an absolute expiration timestamp computed at insertion
    time. Reads (`get`) and writes (`put`) both count as "use" for the purpose
    of LRU ordering. Expired entries are treated as absent and purged lazily on
    access.

    Args:
        capacity: Maximum number of live entries to retain. Must be > 0.
        ttl_seconds: Seconds an entry stays valid after being put. Must be > 0.
    """

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("capacity must be an int")
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")

        self._capacity = capacity
        self._ttl = float(ttl_seconds)
        # Maps key -> (value, expires_at). Ordered by recency (oldest first).
        self._store: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        self._lock = threading.Lock()

    def _now(self) -> float:
        # Monotonic clock so TTL is unaffected by system clock changes.
        return time.monotonic()

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for `key`, or None if absent or expired.

        A successful read marks the entry as most recently used.
        """
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None

            value, expires_at = entry
            if self._now() >= expires_at:
                # Lazily evict the stale entry.
                del self._store[key]
                return None

            # Mark as most recently used.
            self._store.move_to_end(key)
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update `key` with `value`, refreshing its TTL.

        Marks the entry as most recently used. If inserting a new key pushes the
        cache beyond capacity, the least recently used entry is evicted.
        """
        with self._lock:
            expires_at = self._now() + self._ttl

            if key in self._store:
                # Update value/TTL and promote to most recently used.
                self._store[key] = (value, expires_at)
                self._store.move_to_end(key)
                return

            self._store[key] = (value, expires_at)

            # Evict expired or least-recently-used entries until within capacity.
            while len(self._store) > self._capacity:
                self._evict_one()

    def _evict_one(self) -> None:
        """Evict one entry: prefer an expired entry, else the LRU entry.

        Caller must hold the lock.
        """
        now = self._now()
        for k, (_, expires_at) in self._store.items():
            if now >= expires_at:
                del self._store[k]
                return
        # No expired entries found; drop the least recently used (oldest).
        self._store.popitem(last=False)

    def __len__(self) -> int:
        """Number of entries currently stored (may include not-yet-purged stale)."""
        with self._lock:
            return len(self._store)

    def __contains__(self, key: Hashable) -> bool:
        """True if `key` is present and not expired."""
        return self.get(key) is not None
