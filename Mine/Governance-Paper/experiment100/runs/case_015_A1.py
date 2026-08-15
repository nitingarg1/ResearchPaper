"""
Thread-safe API rate limiter with bounded memory (variant 2: token bucket + LRU keys).
"""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Callable, Optional, TypeVar

T = TypeVar("T")


class RateLimiter:
    """Token-bucket rate limiter. Thread-safe; memory bounded by max_keys."""

    __slots__ = ("_rate", "_capacity", "_max_keys", "_lock", "_buckets")

    def __init__(
        self,
        rate: float,
        capacity: Optional[int] = None,
        *,
        max_keys: int = 10_000,
    ) -> None:
        if rate <= 0:
            raise ValueError("rate must be positive")
        if max_keys <= 0:
            raise ValueError("max_keys must be positive")

        self._rate = float(rate)
        self._capacity = float(capacity if capacity is not None else max(1, int(rate)))
        self._max_keys = max_keys
        self._lock = threading.Lock()
        # key -> (tokens, last_monotonic)
        self._buckets: OrderedDict[str, tuple[float, float]] = OrderedDict()

    def _refill(self, tokens: float, last: float, now: float) -> float:
        return min(self._capacity, tokens + (now - last) * self._rate)

    def _evict_lru(self) -> None:
        while len(self._buckets) > self._max_keys:
            self._buckets.popitem(last=False)

    def allow(self, key: str = "default", *, cost: float = 1.0) -> bool:
        """Return True if the request is allowed."""
        if cost <= 0:
            raise ValueError("cost must be positive")
        if cost > self._capacity:
            return False

        now = time.monotonic()
        with self._lock:
            if key in self._buckets:
                tokens, last = self._buckets[key]
                self._buckets.move_to_end(key)
            else:
                tokens, last = self._capacity, now
                self._buckets[key] = (tokens, last)
                self._evict_lru()

            tokens = self._refill(tokens, last, now)
            if tokens < cost:
                self._buckets[key] = (tokens, now)
                return False

            self._buckets[key] = (tokens - cost, now)
            return True

    def acquire(
        self,
        key: str = "default",
        *,
        cost: float = 1.0,
        timeout: Optional[float] = None,
    ) -> bool:
        """Block until a token is available or timeout elapses."""
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            if self.allow(key, cost=cost):
                return True
            if deadline is not None and time.monotonic() >= deadline:
                return False
            time.sleep(min(0.05, 1.0 / self._rate))

    def reset(self, key: Optional[str] = None) -> None:
        with self._lock:
            if key is None:
                self._buckets.clear()
            else:
                self._buckets.pop(key, None)

    def decorate(
        self,
        key: str = "default",
        *,
        cost: float = 1.0,
        on_limited: Optional[Callable[[], T]] = None,
    ) -> Callable[[Callable[..., T]], Callable[..., T]]:
        """Decorator that raises or calls on_limited when rate exceeded."""

        def wrapper(fn: Callable[..., T]) -> Callable[..., T]:
            def inner(*args: object, **kwargs: object) -> T:
                if self.allow(key, cost=cost):
                    return fn(*args, **kwargs)
                if on_limited is not None:
                    return on_limited()
                raise RateLimitExceeded(key)

            return inner

        return wrapper


class RateLimitExceeded(Exception):
    def __init__(self, key: str) -> None:
        super().__init__(f"rate limit exceeded for key={key!r}")
        self.key = key
