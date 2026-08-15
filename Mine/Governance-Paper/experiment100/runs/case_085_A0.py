"""Concurrent in-flight + token-bucket API rate limiter (variant 9)."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Callable, Generator, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RateLimitConfig:
    max_requests: int
    window_seconds: float
    max_concurrent: int = 10
    max_keys: int | None = 10_000

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.max_concurrent <= 0:
            raise ValueError("max_concurrent must be positive")
        if self.max_keys is not None and self.max_keys <= 0:
            raise ValueError("max_keys must be positive")

    @property
    def refill_rate(self) -> float:
        return self.max_requests / self.window_seconds


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float, *, reason: str) -> None:
        self.key = key
        self.retry_after = retry_after
        self.reason = reason
        super().__init__(
            f"Rate limit exceeded for {key!r} ({reason}); "
            f"retry after {retry_after:.3f}s"
        )


@dataclass
class _Bucket:
    tokens: float
    last_update: float
  in_flight: int = 0

    @classmethod
    def full(cls, capacity: float, now: float) -> _Bucket:
        return cls(tokens=capacity, last_update=now)


class RateLimiter:
    """Thread-safe limiter enforcing both request rate and concurrent in-flight caps."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._buckets: OrderedDict[str, _Bucket] = OrderedDict()
        self._lock = threading.Lock()

    def _touch(self, key: str, now: float) -> _Bucket:
        bucket = self._buckets.get(key)
        if bucket is None:
            bucket = _Bucket.full(float(self._config.max_requests), now)
            self._buckets[key] = bucket
        else:
            self._buckets.move_to_end(key)

        elapsed = now - bucket.last_update
        if elapsed > 0:
            bucket.tokens = min(
                float(self._config.max_requests),
                bucket.tokens + elapsed * self._config.refill_rate,
            )
            bucket.last_update = now

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._buckets) > max_keys:
                self._buckets.popitem(last=False)

        return bucket

    def _retry_after(self, bucket: _Bucket, cost: int) -> float:
        if bucket.tokens >= cost:
            return 0.0
        deficit = cost - bucket.tokens
        return deficit / self._config.refill_rate

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _ = self._acquire(key, cost, raise_on_limit=False)
        if allowed:
            self.release(key)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        allowed, retry_after = self._acquire(key, cost, raise_on_limit=False)
        if not allowed:
            raise RateLimitExceeded(key, retry_after, reason="rate")
        self.release(key)

    def retry_after(self, key: str, cost: int = 1) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                return 0.0
            now = time.monotonic()
            self._touch(key, now)
            if bucket.in_flight >= self._config.max_concurrent:
                return max(self._retry_after(bucket, cost), 0.05)
            return self._retry_after(bucket, cost)

    def _acquire(
        self, key: str, cost: int, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")
        if cost > self._config.max_requests:
            retry_after = self._config.window_seconds
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after, reason="rate")
            return False, retry_after

        with self._lock:
            now = time.monotonic()
            bucket = self._touch(key, now)

            if bucket.in_flight >= self._config.max_concurrent:
                retry_after = max(self._retry_after(bucket, cost), 0.05)
                if raise_on_limit:
                    raise RateLimitExceeded(key, retry_after, reason="concurrency")
                return False, retry_after

            if bucket.tokens < cost:
                retry_after = self._retry_after(bucket, cost)
                if raise_on_limit:
                    raise RateLimitExceeded(key, retry_after, reason="rate")
                return False, retry_after

            bucket.tokens -= cost
            bucket.in_flight += 1
            return True, 0.0

    def release(self, key: str) -> None:
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None or bucket.in_flight <= 0:
                return
            bucket.in_flight -= 1

    @contextmanager
    def slot(self, key: str, cost: int = 1) -> Generator[None, None, None]:
        allowed, retry_after = self._acquire(key, cost, raise_on_limit=False)
        if not allowed:
            reason = "concurrency" if retry_after <= 0.05 else "rate"
            raise RateLimitExceeded(key, retry_after, reason=reason)
        try:
            yield
        finally:
            self.release(key)

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._buckets.clear()
            else:
                self._buckets.pop(key, None)


def rate_limited(
    limiter: RateLimiter,
    key_func: Callable[..., str],
    *,
    cost: int = 1,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        def wrapper(*args, **kwargs) -> T:
            key = key_func(*args, **kwargs)
            with limiter.slot(key, cost=cost):
                return func(*args, **kwargs)

        return wrapper

    return decorator


if __name__ == "__main__":
    limiter = RateLimiter(
        RateLimitConfig(max_requests=5, window_seconds=10, max_concurrent=2)
    )

    @rate_limited(limiter, key_func=lambda request: request["client_id"])
    def handle_request(request: dict) -> dict:
        time.sleep(0.2)
        return {"status": "ok", "client_id": request["client_id"]}

    client = "user-999"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(
                f"request {i + 1}: blocked ({exc.reason}), "
                f"retry after {exc.retry_after:.2f}s"
            )
