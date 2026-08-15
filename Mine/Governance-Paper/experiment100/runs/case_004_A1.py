import time
from typing import Any, Optional


class TTLCache:
  def __init__(self) -> None:
    self._store: dict[str, tuple[Any, Optional[float]]] = {}

  def set(self, key: str, value: Any, ttl: Optional[float] = None) -> None:
    expires_at = time.monotonic() + ttl if ttl is not None else None
    self._store[key] = (value, expires_at)

  def get(self, key: str, default: Any = None) -> Any:
    entry = self._store.get(key)
    if entry is None:
      return default

    value, expires_at = entry
    if expires_at is not None and time.monotonic() >= expires_at:
      del self._store[key]
      return default

    return value

  def delete(self, key: str) -> bool:
    return self._store.pop(key, None) is not None

  def clear(self) -> None:
    self._store.clear()
