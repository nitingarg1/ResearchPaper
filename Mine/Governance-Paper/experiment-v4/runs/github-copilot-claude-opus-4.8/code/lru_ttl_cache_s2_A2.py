"""Least-recently-used cache with per-entry time-to-live (TTL) expiration."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional


class LRUCache:
    """A thread-safe LRU cache where each entry also expires after ``ttl_seconds``.

    Eviction policy:
        * On a successful ``get`` the entry is marked most-recently-used.
        * Entries older than ``ttl_seconds`` are treated as misses and removed
          lazily on access.
        * When ``put`` would exceed ``capacity``, the least-recently-used entry
          is evicted.

    Semantics:
        * ``put`` on an existing key updates the value, refreshes recency, and
          resets the TTL clock (it is a fresh write).
        * ``capacity <= 0`` disables storage entirely (nothing is ever cached).
        * ``ttl_seconds <= 0`` makes every entry expire immediately.
        * A monotonic clock is used so wall-clock changes do not affect expiry.
    """

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        self._capacity = int(capacity)
        self._ttl = float(ttl_seconds)
        # key -> (value, expires_at_monotonic)
        self._store: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        self._lock = threading.Lock()

    def _is_expired(self, expires_at: float, now: float) -> bool:
        return now >= expires_at

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for ``key``, or ``None`` if missing or expired.

        A hit refreshes the entry's recency. An expired entry is removed and
        treated as a miss (it does not refresh recency).
        """
        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            value, expires_at = entry
            if self._is_expired(expires_at, now):
                # Dead entry: drop it and report a miss.
                del self._store[key]
                return None
            # Live hit: mark most-recently-used.
            self._store.move_to_end(key)
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update ``key`` with ``value``.

        Refreshes recency and resets the TTL. Evicts the least-recently-used
        entry if inserting exceeds ``capacity``.
        """
        if self._capacity <= 0:
            # Storage disabled; nothing is ever retained.
            return

        now = time.monotonic()
        expires_at = now + self._ttl
        with self._lock:
            # Pop-then-insert avoids stale duplicates and miscounts.
            if key in self._store:
                del self._store[key]
            self._store[key] = (value, expires_at)
            self._store.move_to_end(key)

            # Evict least-recently-used entries until within capacity.
            while len(self._store) > self._capacity:
                self._store.popitem(last=False)

    def __len__(self) -> int:
        """Return the number of currently stored (not lazily purged) entries."""
        with self._lock:
            return len(self._store)

    def __contains__(self, key: Hashable) -> bool:
        """Return ``True`` if ``key`` is present and not expired."""
        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return False
            _, expires_at = entry
            if self._is_expired(expires_at, now):
                del self._store[key]
                return False
            return True
