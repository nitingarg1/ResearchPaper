"""Sliding-window counter API rate limiter (variant 4)."""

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


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


@dataclass
class _Counter:
    previous_count: int = 0
    current_count: int = 0
    window_start: float = 0.0


class RateLimiter:
    """Thread-safe sliding-window counter limiter with bounded key storage."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._counters: OrderedDict[str, _Counter] = OrderedDict()
        self._lock = threading.Lock()

    def _touch(self, key: str, now: float) -> _Counter:
        counter = self._counters.get(key)
        if counter is None:
            counter = _Counter(window_start=now)
            self._counters[key] = counter
        else:
            self._counters.move_to_end(key)

        window = self._config.window_seconds
        elapsed = now - counter.window_start
        if elapsed >= window:
            counter.previous_count = (
                counter.current_count if elapsed < 2 * window else 0
            )
            counter.current_count = 0
            counter.window_start = now

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._counters) > max_keys:
                self._counters.popitem(last=False)

        return counter

    def _estimate(self, counter: _Counter, now: float) -> float:
        window = self._config.window_seconds
        elapsed = now - counter.window_start
        weight = max(0.0, 1.0 - elapsed / window)
        return counter.previous_count * weight + counter.current_count

    def _retry_after(self, counter: _Counter, now: float) -> float:
        window = self._config.window_seconds
        estimate = self._estimate(counter, now)
        if estimate < self._config.max_requests:
            return 0.0
        elapsed = now - counter.window_start
        return max(0.0, window - elapsed)

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str, cost: int = 1) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            counter = self._counters.get(key)
            if counter is None:
                return 0.0
            now = time.monotonic()
            self._touch(key, now)
            return self._retry_after(counter, now)

    def _consume(
        self, key: str, cost: int, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")

        with self._lock:
            now = time.monotonic()
            counter = self._touch(key, now)
            estimate = self._estimate(counter, now)

            if estimate + cost <= self._config.max_requests:
                counter.current_count += cost
                return True, 0.0

            retry_after = self._retry_after(counter, now)
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after)
            return False, retry_after


def rate_limited(
    limiter: RateLimiter,
    key_func: Callable[..., str],
    *,
    cost: int = 1,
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

    client = "user-321"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
