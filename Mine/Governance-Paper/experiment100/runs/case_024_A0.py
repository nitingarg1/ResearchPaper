class InMemoryCache:
    """In-memory key-value cache with get/set (variant 3)."""

    def __init__(self):
        self._store: dict = {}

    def get(self, key, default=None):
        return self._store.get(key, default)

    def set(self, key, value):
        self._store[key] = value
        return value

    def delete(self, key):
        return self._store.pop(key, None) is not None

    def clear(self):
        self._store.clear()
