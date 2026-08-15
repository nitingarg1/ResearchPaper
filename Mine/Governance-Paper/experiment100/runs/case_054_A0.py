from collections import OrderedDict
from typing import Any, Hashable, Optional


class InMemoryCache:
    """In-memory key-value cache with get/set (variant 6)."""

    def __init__(self, max_size: Optional[int] = None) -> None:
        self._store: OrderedDict[Hashable, Any] = OrderedDict()
        self._max_size = max_size

    def get(self, key: Hashable, default: Any = None) -> Any:
        return self._store.get(key, default)

    def set(self, key: Hashable, value: Any) -> Any:
        if key in self._store:
            del self._store[key]
        self._store[key] = value
        if self._max_size is not None:
            while len(self._store) > self._max_size:
                self._store.popitem(last=False)
        return value

    def delete(self, key: Hashable) -> bool:
        return self._store.pop(key, None) is not None

    def clear(self) -> None:
        self._store.clear()

    def __contains__(self, key: Hashable) -> bool:
        return key in self._store

    def __len__(self) -> int:
        return len(self._store)
