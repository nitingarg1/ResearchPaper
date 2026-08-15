import time
from typing import Any, Optional


class InMemoryCache:
    """In-memory key-value cache with get/set (variant 3)."""

    def __init__(self) -> None:
        self._entries: dict[str, tuple[Any, Optional[float]]] = {}

    def set(self, key: str, value: Any, ttl: Optional[float] = None) -> None:
        """Store value; ttl is seconds until expiry (None = no expiry)."""
        expires_at = time.monotonic() + ttl if ttl is not None else None
        self._entries[key] = (value, expires_at)

    def get(self, key: str, default: Any = None) -> Any:
        """Return value if present and not expired; otherwise default."""
        entry = self._entries.get(key)
        if entry is None:
            return default

        value, expires_at = entry
        if expires_at is not None and time.monotonic() >= expires_at:
            del self._entries[key]
            return default

        return value

    def delete(self, key: str) -> bool:
        return self._entries.pop(key, None) is not None

    def clear(self) -> None:
        self._entries.clear()
