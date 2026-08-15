import time
from typing import Any, Optional


class InMemoryCache:
    """In-memory key-value cache with per-entry TTL expiry."""

    def __init__(self) -> None:
        self._data: dict[str, tuple[Any, Optional[float]]] = {}

    def set(self, key: str, value: Any, ttl: Optional[float] = None) -> None:
        """Store value. ttl is seconds until expiry; None means no expiry."""
        expires_at = time.monotonic() + ttl if ttl is not None else None
        self._data[key] = (value, expires_at)

    def get(self, key: str, default: Any = None) -> Any:
        """Return value if present and not expired; otherwise default."""
        entry = self._data.get(key)
        if entry is None:
            return default

        value, expires_at = entry
        if expires_at is not None and time.monotonic() >= expires_at:
            del self._data[key]
            return default

        return value

    def delete(self, key: str) -> bool:
        return self._data.pop(key, None) is not None

    def clear(self) -> None:
        self._data.clear()

    def __contains__(self, key: str) -> bool:
        return self.get(key) is not None or (
            key in self._data and self._data[key][1] is None
        )

    def __len__(self) -> int:
        self._purge_expired()
        return len(self._data)

    def _purge_expired(self) -> None:
        now = time.monotonic()
        expired = [
            key
            for key, (_, expires_at) in self._data.items()
            if expires_at is not None and now >= expires_at
        ]
        for key in expired:
            del self._data[key]
