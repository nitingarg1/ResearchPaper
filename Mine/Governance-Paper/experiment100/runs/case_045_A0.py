"""Leaky-bucket API rate limiter (variant 5)."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RateLimitConfig:
    max_requests: int
    window_seconds: float
    max_keys: int | None = 10_000

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.max_keys is not None and self.max_keys <= 0:
            raise ValueError("max_keys must be positive")

    @property
    def leak_rate(self) -> float:
        return self.max_requests / self.window_seconds


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


@dataclass
class _Bucket:
    level: float = 0.0
    last_update: float = 0.0


class RateLimiter:
    """Thread-safe leaky-bucket limiter with bounded key storage."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._buckets: OrderedDict[str, _Bucket] = OrderedDict()
        self._lock = threading.Lock()

    def _touch(self, key: str, now: float) -> _Bucket:
        bucket = self._buckets.get(key)
        if bucket is None:
            bucket = _Bucket(level=0.0, last_update=now)
            self._buckets[key] = bucket
        else:
            self._buckets.move_to_end(key)

        elapsed = now - bucket.last_update
        if elapsed > 0:
            bucket.level = max(0.0, bucket.level - elapsed * self._config.leak_rate)
            bucket.last_update = now

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._buckets) > max_keys:
                self._buckets.popitem(last=False)

        return bucket

    def _retry_after(self, bucket: _Bucket, cost: float) -> float:
        overflow = bucket.level + cost - self._config.max_requests
        if overflow <= 0:
            return 0.0
        return overflow / self._config.leak_rate

    def allow(self, key: str, cost: float = 1.0) -> bool:
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: float = 1.0) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str, cost: float = 1.0) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                return 0.0
            now = time.monotonic()
            self._touch(key, now)
            return self._retry_after(bucket, cost)

    def _consume(
        self, key: str, cost: float, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")
        if cost > self._config.max_requests:
            retry_after = cost / self._config.leak_rate
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after)
            return False, retry_after

        with self._lock:
            now = time.monotonic()
            bucket = self._touch(key, now)
            retry_after = self._retry_after(bucket, cost)

            if retry_after > 0:
                if raise_on_limit:
                    raise RateLimitExceeded(key, retry_after)
                return False, retry_after

            bucket.level += cost
            return True, 0.0


def rate_limited(
    limiter: RateLimiter,
    key_func: Callable[..., str],
    *,
    cost: float = 1.0,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        def wrapper(*args, **kwargs) -> T:
            limiter.check(key_func(*args, **kwargs), cost=cost)
            return func(*args, **kwargs)

        return wrapper

    return decorator


if __name__ == "__main__":
    limiter = RateLimiter(RateLimitConfig(max_requests=5, window_seconds=10))

    @rate_limited(limiter, key_func=lambda request: request["client_id"])
    def handle_request(request: dict) -> dict:
        return {"status": "ok", "client_id": request["client_id"]}

    client = "user-555"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
