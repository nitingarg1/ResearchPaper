"""In-memory key-value cache with get/set (variant 8)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Generic, Hashable, Optional, TypeVar

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


@dataclass
class _Node(Generic[K, V]):
    key: K
    value: V
    prev: Optional["_Node[K, V]"] = None
    next: Optional["_Node[K, V]"] = None


class InMemoryCache(Generic[K, V]):
    """LRU in-memory cache backed by an explicit doubly-linked list (variant 8)."""

    def __init__(self, max_size: Optional[int] = None) -> None:
        self._max_size = max_size
        self._map: dict[K, _Node[K, V]] = {}
        self._head: Optional[_Node[K, V]] = None
        self._tail: Optional[_Node[K, V]] = None

    def get(self, key: K, default: Any = None) -> Any:
        node = self._map.get(key)
        if node is None:
            return default
        self._move_to_front(node)
        return node.value

    def set(self, key: K, value: V) -> V:
        node = self._map.get(key)
        if node is not None:
            node.value = value
            self._move_to_front(node)
        else:
            node = _Node(key=key, value=value)
            self._map[key] = node
            self._insert_front(node)
            if self._max_size is not None:
                while len(self._map) > self._max_size:
                    self._evict_lru()
        return value

    def delete(self, key: K) -> bool:
        node = self._map.pop(key, None)
        if node is None:
            return False
        self._unlink(node)
        return True

    def clear(self) -> None:
        self._map.clear()
        self._head = None
        self._tail = None

    def __contains__(self, key: K) -> bool:
        return key in self._map

    def __len__(self) -> int:
        return len(self._map)

    def _insert_front(self, node: _Node[K, V]) -> None:
        node.prev = None
        node.next = self._head
        if self._head is not None:
            self._head.prev = node
        else:
            self._tail = node
        self._head = node

    def _move_to_front(self, node: _Node[K, V]) -> None:
        if self._head is node:
            return
        self._unlink(node)
        self._insert_front(node)

    def _unlink(self, node: _Node[K, V]) -> None:
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self._head = node.next
        if node.next is not None:
            node.next.prev = node.prev
        else:
            self._tail = node.prev
        node.prev = None
        node.next = None

    def _evict_lru(self) -> None:
        if self._tail is None:
            return
        key = self._tail.key
        self._unlink(self._tail)
        del self._map[key]
