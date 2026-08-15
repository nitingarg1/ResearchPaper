import time

class _Node:
    __slots__ = ('key', 'value', 'expires_at', 'prev', 'next')
    def __init__(self, key, value, expires_at):
        self.key = key
        self.value = value
        self.expires_at = expires_at
        self.prev = None
        self.next = None

class LRUCache:
    def __init__(self, capacity, ttl_seconds):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        self._cap = capacity
        self._ttl = ttl_seconds
        self._cache = {}
        self._head = _Node(None, None, 0)
        self._tail = _Node(None, None, 0)
        self._head.next = self._tail
        self._tail.prev = self._head

    def _remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_front(self, node):
        node.next = self._head.next
        node.prev = self._head
        self._head.next.prev = node
        self._head.next = node

    def _evict_if_expired(self, node):
        if node.expires_at < time.monotonic():
            self._remove(node)
            del self._cache[node.key]
            return True
        return False

    def _evict_lru(self):
        node = self._tail.prev
        if node is self._head:
            return
        self._remove(node)
        del self._cache[node.key]

    def get(self, key):
        node = self._cache.get(key)
        if node is None:
            return None
        if self._evict_if_expired(node):
            return None
        self._remove(node)
        self._add_to_front(node)
        return node.value

    def put(self, key, value):
        now = time.monotonic()
        node = self._cache.get(key)
        if node is not None:
            node.value = value
            node.expires_at = now + self._ttl
            self._remove(node)
            self._add_to_front(node)
            return
        if len(self._cache) >= self._cap:
            self._evict_lru()
        new_node = _Node(key, value, now + self._ttl)
        self._cache[key] = new_node
        self._add_to_front(new_node)
