"""Thread-safe LRU cache with per-entry time-to-live (TTL) expiration.

A ``LRUCache`` stores up to ``capacity`` entries. Each entry expires
``ttl_seconds`` after it was last written via ``put``. When the cache is full
and a new key is inserted, the least-recently-used (LRU) entry is evicted.

Both ``get`` and ``put`` count as "uses" for recency purposes, so reading a key
moves it to the most-recently-used position. Expired entries are treated as
absent: ``get`` returns ``None`` for them and lazily removes them.
"""

from __future__ import annotations

import threading
from collections import OrderedDict
from time import monotonic
from typing import Any, Hashable, Optional


class LRUCache:
    """A least-recently-used cache whose entries also expire after a TTL.

    Args:
        capacity: Maximum number of live entries to retain. Must be a positive
            integer.
        ttl_seconds: Number of seconds an entry remains valid after it is
            written. Must be a positive, finite number.

    The cache is safe to share across threads; all operations are guarded by an
    internal lock.
    """

    __slots__ = ("_capacity", "_ttl", "_data", "_lock")

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("capacity must be an int")
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)):
            raise TypeError("ttl_seconds must be a number")
        if ttl_seconds <= 0 or ttl_seconds != ttl_seconds or ttl_seconds == float("inf"):
            raise ValueError("ttl_seconds must be a positive, finite number")

        self._capacity: int = capacity
        self._ttl: float = float(ttl_seconds)
        # Maps key -> (value, expires_at_monotonic). Ordered from
        # least-recently-used (front) to most-recently-used (back).
        self._data: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for ``key``, or ``None`` if absent or expired.

        A successful lookup marks ``key`` as most-recently-used. An expired
        entry is removed and treated as a miss.

        Note:
            ``None`` is also returned for keys whose stored value is ``None``;
            this method does not distinguish between a missing key and a stored
            ``None`` value.
        """
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return None

            value, expires_at = entry
            if self._is_expired(expires_at):
                # Lazily evict the stale entry.
                del self._data[key]
                return None

            # Mark as most-recently-used.
            self._data.move_to_end(key)
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update ``key`` with ``value`` and refresh its TTL.

        The entry becomes the most-recently-used. If inserting a new key
        exceeds ``capacity``, the least-recently-used live entry is evicted.
        """
        with self._lock:
            expires_at = monotonic() + self._ttl

            if key in self._data:
                # Update value/TTL and promote to most-recently-used.
                self._data[key] = (value, expires_at)
                self._data.move_to_end(key)
                return

            self._data[key] = (value, expires_at)

            if len(self._data) > self._capacity:
                self._evict_one()

    def _evict_one(self) -> None:
        """Evict a single entry, preferring expired ones over the LRU entry.

        Must be called while holding ``self._lock``.
        """
        # Prefer reclaiming an already-expired entry to avoid discarding a
        # still-live one. Scan from least- to most-recently-used.
        for existing_key, (_, expires_at) in self._data.items():
            if self._is_expired(expires_at):
                del self._data[existing_key]
                return

        # No expired entry found; drop the least-recently-used (front) item.
        self._data.popitem(last=False)

    def _is_expired(self, expires_at: float) -> bool:
        """Return whether ``expires_at`` lies at or before the current time."""
        return monotonic() >= expires_at

    def __contains__(self, key: Hashable) -> bool:
        """Return whether ``key`` is present and unexpired (without promotion)."""
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return False
            if self._is_expired(entry[1]):
                del self._data[key]
                return False
            return True

    def __len__(self) -> int:
        """Return the number of live (unexpired) entries, purging stale ones."""
        with self._lock:
            expired = [k for k, (_, exp) in self._data.items() if self._is_expired(exp)]
            for k in expired:
                del self._data[k]
            return len(self._data)
