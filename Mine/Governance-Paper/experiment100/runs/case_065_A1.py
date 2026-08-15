"""Hierarchical (global + per-key) API rate limiter (variant 7)."""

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
    global_max_requests: int | None = None
    global_window_seconds: float | None = None
    max_keys: int | None = 10_000

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.max_keys is not None and self.max_keys <= 0:
            raise ValueError("max_keys must be positive")
        if self.global_max_requests is not None:
            if self.global_max_requests <= 0:
                raise ValueError("global_max_requests must be positive")
            if self.global_window_seconds is None or self.global_window_seconds <= 0:
                raise ValueError("global_window_seconds must be positive")


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


@dataclass
class _Bucket:
    tokens: float
    last_update: float

    @classmethod
    def full(cls, capacity: float, now: float) -> _Bucket:
        return cls(tokens=capacity, last_update=now)


class RateLimiter:
    """Thread-safe hierarchical limiter: per-key cap plus optional global cap."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._lock = threading.Lock()
        self._key_buckets: OrderedDict[str, _Bucket] = OrderedDict()
        self._key_rate = config.max_requests / config.window_seconds
        self._global_bucket: _Bucket | None = None
        self._global_rate: float | None = None
        if config.global_max_requests is not None:
            assert config.global_window_seconds is not None
            self._global_rate = (
                config.global_max_requests / config.global_window_seconds
            )

    def _refill(self, bucket: _Bucket, capacity: float, rate: float, now: float) -> None:
        elapsed = now - bucket.last_update
        if elapsed > 0:
            bucket.tokens = min(capacity, bucket.tokens + elapsed * rate)
            bucket.last_update = now

    def _touch_key(self, key: str, now: float) -> _Bucket:
        bucket = self._key_buckets.get(key)
        if bucket is None:
            bucket = _Bucket.full(float(self._config.max_requests), now)
            self._key_buckets[key] = bucket
        else:
            self._key_buckets.move_to_end(key)

        self._refill(
            bucket,
            float(self._config.max_requests),
            self._key_rate,
            now,
        )

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._key_buckets) > max_keys:
                self._key_buckets.popitem(last=False)

        return bucket

    def _global(self, now: float) -> _Bucket | None:
        if self._global_rate is None or self._config.global_max_requests is None:
            return None
        if self._global_bucket is None:
            self._global_bucket = _Bucket.full(
                float(self._config.global_max_requests), now
            )
        else:
            assert self._config.global_window_seconds is not None
            self._refill(
                self._global_bucket,
                float(self._config.global_max_requests),
                self._global_rate,
                now,
            )
        return self._global_bucket

    def _retry_after(self, bucket: _Bucket, capacity: float, rate: float, cost: float) -> float:
        if bucket.tokens >= cost:
            return 0.0
        return (cost - bucket.tokens) / rate

    def allow(self, key: str, cost: float = 1.0) -> bool:
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: float = 1.0) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str, cost: float = 1.0) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            now = time.monotonic()
            key_bucket = self._key_buckets.get(key)
            waits: list[float] = []
            if key_bucket is not None:
                self._refill(
                    key_bucket,
                    float(self._config.max_requests),
                    self._key_rate,
                    now,
                )
                waits.append(
                    self._retry_after(
                        key_bucket,
                        float(self._config.max_requests),
                        self._key_rate,
                        cost,
                    )
                )
            global_bucket = self._global(now)
            if global_bucket is not None:
                assert self._global_rate is not None
                assert self._config.global_max_requests is not None
                waits.append(
                    self._retry_after(
                        global_bucket,
                        float(self._config.global_max_requests),
                        self._global_rate,
                        cost,
                    )
                )
            return max(waits) if waits else 0.0

    def _consume(
        self, key: str, cost: float, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")

        with self._lock:
            now = time.monotonic()
            key_bucket = self._touch_key(key, now)
            key_wait = self._retry_after(
                key_bucket,
                float(self._config.max_requests),
                self._key_rate,
                cost,
            )

            global_wait = 0.0
            global_bucket = self._global(now)
            if global_bucket is not None:
                assert self._global_rate is not None
                assert self._config.global_max_requests is not None
                global_wait = self._retry_after(
                    global_bucket,
                    float(self._config.global_max_requests),
                    self._global_rate,
                    cost,
                )

            retry_after = max(key_wait, global_wait)
            if retry_after > 0:
                if raise_on_limit:
                    raise RateLimitExceeded(key, retry_after)
                return False, retry_after

            key_bucket.tokens -= cost
            if global_bucket is not None:
                global_bucket.tokens -= cost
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
    limiter = RateLimiter(
        RateLimitConfig(
            max_requests=5,
            window_seconds=10.0,
            global_max_requests=20,
            global_window_seconds=10.0,
        )
    )

    @rate_limited(limiter, key_func=lambda request: request["client_id"])
    def handle_request(request: dict) -> dict:
        return {"status": "ok", "client_id": request["client_id"]}

    client = "user-777"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
