import time
from dataclasses import dataclass
from typing import Any, Hashable, Optional


@dataclass
class _Entry:
    value: Any
    expires_at: Optional[float]  # monotonic deadline; None = never expires


class InMemoryCache:
    """In-memory key-value cache with get/set (variant 6)."""

    def __init__(self) -> None:
        self._store: dict[Hashable, _Entry] = {}

    def set(self, key: Hashable, value: Any, ttl: Optional[float] = None) -> None:
        """Store value under key. ttl is seconds until expiry; None means no expiry."""
        expires_at = time.monotonic() + ttl if ttl is not None else None
        self._store[key] = _Entry(value=value, expires_at=expires_at)

    def get(self, key: Hashable, default: Any = None) -> Any:
        """Return value if present and not expired; otherwise default."""
        entry = self._store.get(key)
        if entry is None:
            return default

        if entry.expires_at is not None and time.monotonic() >= entry.expires_at:
            del self._store[key]
            return default

        return entry.value

    def delete(self, key: Hashable) -> bool:
        return self._store.pop(key, None) is not None

    def clear(self) -> None:
        self._store.clear()

    def purge_expired(self) -> int:
        """Remove all expired entries. Returns the number removed."""
        now = time.monotonic()
        expired = [
            key
            for key, entry in self._store.items()
            if entry.expires_at is not None and now >= entry.expires_at
        ]
        for key in expired:
            del self._store[key]
        return len(expired)
