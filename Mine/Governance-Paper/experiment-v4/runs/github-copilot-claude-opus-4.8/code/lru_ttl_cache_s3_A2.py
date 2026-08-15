"""A thread-safe LRU cache with per-entry time-to-live (TTL) expiration.

Each entry is evicted when either:
  * the cache exceeds its capacity (least-recently-used entry is removed), or
  * the entry's age reaches ``ttl_seconds`` (lazy expiration on access).

Recency is updated on every successful ``get`` and on every ``put``. Time is
measured with a monotonic clock so that system clock adjustments cannot cause
entries to expire early or live longer than intended.
"""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Any, Hashable, Optional


class LRUCache:
    """A least-recently-used cache whose entries also expire after a TTL.

    Args:
        capacity: Maximum number of live entries to retain. Must be >= 1.
        ttl_seconds: Lifetime of each entry in seconds. Must be > 0.

    Notes:
        ``get`` returns ``None`` both for a missing key and for a key whose
        stored value is ``None``; the two cases are indistinguishable by design.
        Storing ``None`` is therefore not recommended if absence must be
        detected.
    """

    __slots__ = ("_capacity", "_ttl", "_data", "_lock", "_clock")

    def __init__(self, capacity: int, ttl_seconds: float) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("capacity must be an int")
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if not isinstance(ttl_seconds, (int, float)) or isinstance(ttl_seconds, bool):
            raise TypeError("ttl_seconds must be a number")
        if not ttl_seconds > 0:
            raise ValueError("ttl_seconds must be > 0")

        self._capacity: int = capacity
        self._ttl: float = float(ttl_seconds)
        # key -> (value, expires_at_monotonic). Ordered from LRU (front) to MRU (back).
        self._data: "OrderedDict[Hashable, tuple[Any, float]]" = OrderedDict()
        self._lock = threading.Lock()
        self._clock = time.monotonic

    def get(self, key: Hashable) -> Optional[Any]:
        """Return the value for ``key`` if present and unexpired, else ``None``.

        A successful lookup marks the entry as most-recently-used. An expired
        entry is treated as a miss and removed.
        """
        now = self._clock()
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return None
            value, expires_at = entry
            if now >= expires_at:
                # Lazily evict the expired entry; this is a miss.
                del self._data[key]
                return None
            self._data.move_to_end(key)  # mark most-recently-used
            return value

    def put(self, key: Hashable, value: Any) -> None:
        """Insert or update ``key`` with ``value``, refreshing its TTL.

        The entry becomes most-recently-used. If inserting a new key would
        exceed capacity, the least-recently-used live entry is evicted first.
        """
        now = self._clock()
        expires_at = now + self._ttl
        with self._lock:
            if key in self._data:
                # Update in place and refresh recency + TTL.
                self._data[key] = (value, expires_at)
                self._data.move_to_end(key)
                return

            # New key: enforce capacity before inserting.
            while len(self._data) >= self._capacity:
                # popitem(last=False) removes the least-recently-used entry.
                self._data.popitem(last=False)

            self._data[key] = (value, expires_at)

    def __len__(self) -> int:
        """Return the number of entries currently stored (may include not-yet-purged expired ones)."""
        with self._lock:
            return len(self._data)

    def __contains__(self, key: Hashable) -> bool:
        """Return True if ``key`` is present and unexpired (does not affect recency)."""
        now = self._clock()
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return False
            return now < entry[1]
