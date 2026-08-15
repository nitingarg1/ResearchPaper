"""In-memory key-value cache with get/set (variant 9)."""

from __future__ import annotations

from typing import Any, Hashable, Iterator


class InMemoryCache:
    """Simple in-memory key-value cache (variant 9)."""

    def __init__(self) -> None:
        self._store: dict[Hashable, Any] = {}

    def get(self, key: Hashable, default: Any = None) -> Any:
        return self._store.get(key, default)

    def set(self, key: Hashable, value: Any) -> Any:
        self._store[key] = value
        return value

    def delete(self, key: Hashable) -> bool:
        return self._store.pop(key, None) is not None

    def clear(self) -> None:
        self._store.clear()

    def keys(self) -> Iterator[Hashable]:
        return iter(self._store)

    def __contains__(self, key: Hashable) -> bool:
        return key in self._store

    def __len__(self) -> int:
        return len(self._store)
