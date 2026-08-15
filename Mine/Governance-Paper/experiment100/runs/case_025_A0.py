"""Fixed-window API rate limiter (variant 3)."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Callable, TypeVar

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


@dataclass
class _Window:
    count: int = 0
    window_start: float = 0.0


class RateLimiter:
    """API rate limiter keyed by client identifier (IP, API key, user id, etc.)."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._windows: dict[str, _Window] = {}
        self._lock = threading.Lock()

    def _current_window(self, key: str, now: float) -> _Window:
        window = self._windows.get(key)
        if window is None or now - window.window_start >= self._config.window_seconds:
            window = _Window(count=0, window_start=now)
            self._windows[key] = window
        return window

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str) -> float:
        with self._lock:
            now = time.monotonic()
            window = self._windows.get(key)
            if window is None:
                return 0.0
            elapsed = now - window.window_start
            if elapsed >= self._config.window_seconds:
                return 0.0
            if window.count < self._config.max_requests:
                return 0.0
            return self._config.window_seconds - elapsed

    def _consume(
        self, key: str, cost: int, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")

        with self._lock:
            now = time.monotonic()
            window = self._current_window(key, now)

            if window.count + cost <= self._config.max_requests:
                window.count += cost
                return True, 0.0

            retry_after = self._config.window_seconds - (now - window.window_start)
            retry_after = max(0.0, retry_after)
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

    client = "user-789"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
