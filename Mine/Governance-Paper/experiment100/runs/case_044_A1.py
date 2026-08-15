import time
import threading
from typing import Any, Optional


class InMemoryCache:
    """Thread-safe in-memory cache with per-entry TTL expiry."""

    def __init__(self) -> None:
        self._data: dict[str, tuple[Any, Optional[float]]] = {}
        self._lock = threading.RLock()

    def set(self, key: str, value: Any, ttl: Optional[float] = None) -> None:
        """
        Store value under key.

        ttl: seconds until expiry; None means the entry never expires.
        """
        expires_at = (time.monotonic() + ttl) if ttl is not None else None
        with self._lock:
            self._data[key] = (value, expires_at)

    def get(self, key: str, default: Any = None) -> Any:
        """Return value for key, or default if missing or expired."""
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return default

            value, expires_at = entry
            if expires_at is not None and time.monotonic() >= expires_at:
                del self._data[key]
                return default

            return value

    def delete(self, key: str) -> bool:
        """Remove key. Returns True if it existed."""
        with self._lock:
            return self._data.pop(key, None) is not None

    def clear(self) -> None:
        """Remove all entries."""
        with self._lock:
            self._data.clear()

    def purge_expired(self) -> int:
        """Eagerly remove expired entries. Returns count removed."""
        now = time.monotonic()
        removed = 0
        with self._lock:
            expired_keys = [
                key
                for key, (_, expires_at) in self._data.items()
                if expires_at is not None and now >= expires_at
            ]
            for key in expired_keys:
                del self._data[key]
                removed += 1
        return removed
