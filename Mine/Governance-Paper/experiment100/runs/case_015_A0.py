"""Sliding-window rate limiter for API requests."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Callable, Deque, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RateLimitConfig:
    max_requests: int
    window_seconds: float

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


class SlidingWindowLimiter:
    """Per-key sliding window limiter."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._timestamps: dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, key: str, now: float) -> Deque[float]:
        window = self._timestamps[key]
        cutoff = now - self._config.window_seconds
        while window and window[0] <= cutoff:
            window.popleft()
        return window

    def allow(self, key: str) -> bool:
        allowed, _ = self._consume(key, raise_on_limit=False)
        return allowed

    def check(self, key: str) -> None:
        self._consume(key, raise_on_limit=True)

    def retry_after(self, key: str) -> float:
        with self._lock:
            now = time.monotonic()
            window = self._prune(key, now)
            if len(window) < self._config.max_requests:
                return 0.0
            return max(0.0, window[0] + self._config.window_seconds - now)

    def _consume(self, key: str, *, raise_on_limit: bool) -> tuple[bool, float]:
        with self._lock:
            now = time.monotonic()
            window = self._prune(key, now)

            if len(window) < self._config.max_requests:
                window.append(now)
                return True, 0.0

            retry_after = max(0.0, window[0] + self._config.window_seconds - now)
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after)
            return False, retry_after


class RateLimiter:
    """API rate limiter keyed by client identifier."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._limiter = SlidingWindowLimiter(config)

    def allow(self, key: str) -> bool:
        return self._limiter.allow(key)

    def check(self, key: str) -> None:
        self._limiter.check(key)

    def retry_after(self, key: str) -> float:
        return self._limiter.retry_after(key)


def rate_limited(
    limiter: RateLimiter,
    key_func: Callable[..., str],
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        def wrapper(*args, **kwargs) -> T:
            limiter.check(key_func(*args, **kwargs))
            return func(*args, **kwargs)

        return wrapper

    return decorator


if __name__ == "__main__":
    limiter = RateLimiter(RateLimitConfig(max_requests=5, window_seconds=10))

    @rate_limited(limiter, key_func=lambda request: request["client_id"])
    def handle_request(request: dict) -> dict:
        return {"status": "ok", "client_id": request["client_id"]}

    client = "user-456"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
