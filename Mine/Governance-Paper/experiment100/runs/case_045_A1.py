"""GCRA (Generic Cell Rate Algorithm) API rate limiter (variant 5)."""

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
    max_keys: int = 10_000

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.max_keys <= 0:
            raise ValueError("max_keys must be positive")

    @property
    def emission_interval(self) -> float:
        return self.window_seconds / self.max_requests

    @property
    def burst_tolerance(self) -> float:
        return self.window_seconds - self.emission_interval


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


class RateLimiter:
    """Thread-safe GCRA limiter with LRU-bounded per-key state."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._tat: OrderedDict[str, float] = OrderedDict()
        self._lock = threading.Lock()

    def _evict_lru(self) -> None:
        while len(self._tat) > self._config.max_keys:
            self._tat.popitem(last=False)

    def _decide(self, key: str, now: float, cost: int) -> tuple[bool, float]:
        emission = self._config.emission_interval
        tolerance = self._config.burst_tolerance
        increment = emission * cost

        if key in self._tat:
            tat = self._tat[key]
            self._tat.move_to_end(key)
        else:
            tat = now
            self._tat[key] = tat
            self._evict_lru()

        earliest = tat - tolerance
        if now < earliest:
            retry_after = earliest - now
            return False, retry_after

        new_tat = max(tat, now) + increment
        self._tat[key] = new_tat
        return True, 0.0

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str, cost: int = 1) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            tat = self._tat.get(key)
            if tat is None:
                return 0.0
            now = time.monotonic()
            earliest = tat - self._config.burst_tolerance
            if now < earliest:
                return earliest - now
            return 0.0

    def _consume(
        self, key: str, cost: int, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")

        with self._lock:
            now = time.monotonic()
            allowed, retry_after = self._decide(key, now, cost)
            if not allowed and raise_on_limit:
                raise RateLimitExceeded(key, retry_after)
            return allowed, retry_after

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._tat.clear()
            else:
                self._tat.pop(key, None)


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

    client = "user-654"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
