"""In-memory key-value cache with get/set (variant 10)."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Generic, Hashable, Optional, TypeVar

K = TypeVar("K", bound=Hashable)


@dataclass(slots=True)
class _Entry:
    value: Any
    expires_at: Optional[float] = None

    def expired(self, now: float) -> bool:
        return self.expires_at is not None and now >= self.expires_at


class InMemoryCache(Generic[K]):
    """In-memory cache with lazy per-entry TTL expiry (variant 10)."""

    def __init__(self) -> None:
        self._store: dict[K, _Entry] = {}

    def set(self, key: K, value: Any, ttl: Optional[float] = None) -> Any:
        """Store value. ttl is seconds until expiry; None means no expiry."""
        expires_at = time.monotonic() + ttl if ttl is not None else None
        self._store[key] = _Entry(value=value, expires_at=expires_at)
        return value

    def get(self, key: K, default: Any = None) -> Any:
        """Return value if present and not expired; otherwise default."""
        entry = self._store.get(key)
        if entry is None:
            return default

        now = time.monotonic()
        if entry.expired(now):
            del self._store[key]
            return default

        return entry.value

    def delete(self, key: K) -> bool:
        return self._store.pop(key, None) is not None

    def clear(self) -> None:
        self._store.clear()

    def purge_expired(self) -> int:
        """Remove all expired entries. Returns count removed."""
        now = time.monotonic()
        expired = [key for key, entry in self._store.items() if entry.expired(now)]
        for key in expired:
            del self._store[key]
        return len(expired)

    def __contains__(self, key: K) -> bool:
        return self.get(key, default=object()) is not object()

    def __len__(self) -> int:
        self.purge_expired()
        return len(self._store)
