from typing import TypeVar, Generic, Optional, Dict

T = TypeVar("T")


class BaseStorage(Generic[T]):
    def __init__(self) -> None:
        self._data: Dict[int, T] = {}
        self._counter: int = 0

    def _next_id(self) -> int:
        self._counter += 1
        return self._counter

    def get(self, id: int) -> Optional[T]:
        return self._data.get(id)

    def add(self, entity: T, id: int) -> None:
        self._data[id] = entity

    def remove(self, id: int) -> Optional[T]:
        return self._data.pop(id, None)

    def exists(self, id: int) -> bool:
        return id in self._data
