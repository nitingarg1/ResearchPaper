import time
from threading import RLock
from typing import Any, Optional


class TTLCache:
  """Thread-safe in-memory cache with per-entry TTL expiry."""

  def __init__(self) -> None:
    self._store: dict[Any, tuple[Any, Optional[float]]] = {}
    self._lock = RLock()

  def set(self, key: Any, value: Any, ttl: Optional[float] = None) -> None:
    """Store value. ttl is seconds until expiry; None means no expiry."""
    expires_at = time.monotonic() + ttl if ttl is not None else None
    with self._lock:
      self._store[key] = (value, expires_at)

  def get(self, key: Any, default: Any = None) -> Any:
    """Return value if present and not expired; otherwise default."""
    with self._lock:
      entry = self._store.get(key)
      if entry is None:
        return default

      value, expires_at = entry
      if expires_at is not None and time.monotonic() >= expires_at:
        del self._store[key]
        return default

      return value

  def delete(self, key: Any) -> bool:
    with self._lock:
      return self._store.pop(key, None) is not None

  def clear(self) -> None:
    with self._lock:
      self._store.clear()

  def purge_expired(self) -> int:
    """Remove all expired entries. Returns count removed."""
    now = time.monotonic()
    removed = 0
    with self._lock:
      expired = [k for k, (_, exp) in self._store.items() if exp is not None and now >= exp]
      for key in expired:
        del self._store[key]
        removed += 1
    return removed
