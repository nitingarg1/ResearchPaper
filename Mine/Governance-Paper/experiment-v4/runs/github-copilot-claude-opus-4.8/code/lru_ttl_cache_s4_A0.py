"""Thread-safe LRU cache with per-entry TTL expiration.

Provides ``LRUCache``, a fixed-capacity cache that combines two eviction
policies:

* **TTL expiration** -- every entry expires ``ttl_seconds`` after it was last
  written via :meth:`LRUCache.put`. Expired entries are treated as absent.
* **LRU eviction** -- when inserting a new key would exceed ``capacity``, the
  least-recently-used entry is evicted. A successful :meth:`LRUCache.get` or a
  :meth:`LRUCache.put` that overwrites an existing key counts as a use.

Both operations are O(1) and the cache is safe to share across threads.
"""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional

__all__ = ["LRUCache"]


class LRUCache:
    """A least-recently-used cache where entries also expire after a TTL.

    Args:
        capacity: Maximum number of entries to retain. Must be a positive int.
        ttl_seconds: Lifetime of each entry in seconds, measured from its most
            recent ``put``. Must be a positive number.

    Raises:
        ValueError: If ``capacity`` or ``ttl_seconds`` is not positive.
        TypeError: If ``capacity`` is not an integer.
    """

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an integer")
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be a positive number")

        self._capacity = capacity
        self._ttl = float(ttl_seconds)
        # key -> (value, expires_at_monotonic). Ordered from LRU (front) to
        # MRU (back).
        self._data: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        self._lock = threading.Lock()
        # Monotonic clock avoids issues with wall-clock adjustments; injectable
        # for testing.
        self._now = time.monotonic

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for ``key``, or ``None`` if absent or expired.

        A successful lookup marks the entry as most-recently-used. Expired
        entries are removed and reported as missing.
        """
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return None

            value, expires_at = entry
            if self._now() >= expires_at:
                # Lazily evict the stale entry.
                del self._data[key]
                return None

            # Mark as most recently used.
            self._data.move_to_end(key)
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update ``key`` with ``value``, refreshing its TTL.

        Overwriting an existing key marks it most-recently-used. If adding a
        new key exceeds ``capacity``, the least-recently-used entry is evicted.
        """
        with self._lock:
            expires_at = self._now() + self._ttl
            if key in self._data:
                # Update in place and promote to most-recently-used.
                self._data[key] = (value, expires_at)
                self._data.move_to_end(key)
                return

            self._data[key] = (value, expires_at)
            self._evict_if_needed()

    def _evict_if_needed(self) -> None:
        """Evict entries until the cache is within capacity.

        Caller must hold ``self._lock``. Prefers discarding already-expired
        entries before falling back to LRU eviction so that live data is kept
        when possible.
        """
        while len(self._data) > self._capacity:
            now = self._now()
            evicted = False
            # Scan from LRU toward MRU for an expired entry to drop first.
            for k, (_, expires_at) in self._data.items():
                if now >= expires_at:
                    del self._data[k]
                    evicted = True
                    break
            if not evicted:
                # No expired entries: drop the least-recently-used one.
                self._data.popitem(last=False)

    def __contains__(self, key: Hashable) -> bool:
        """Return whether ``key`` is present and unexpired (without promoting it)."""
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return False
            if self._now() >= entry[1]:
                del self._data[key]
                return False
            return True

    def __len__(self) -> int:
        """Return the number of unexpired entries currently cached."""
        with self._lock:
            now = self._now()
            return sum(1 for _, exp in self._data.values() if now < exp)
