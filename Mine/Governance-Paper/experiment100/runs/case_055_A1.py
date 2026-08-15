"""Sliding-window log API rate limiter (variant 6)."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict, deque
from dataclasses import dataclass
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RateLimitConfig:
    max_requests: int
    window_seconds: float
    max_keys: int = init
    max_log_entries: int | None = None

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.max_keys <= 0:
            raise ValueError("max_keys must be positive")
        if self.max_log_entries is not None and self.max_log_entries <= 0:
            raise ValueError("max_log_entries must be positive")

    @property
    def log_limit(self) -> int:
        return self.max_log_entries or self.max_requests


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


class RateLimiter:
    """Thread-safe sliding-window log limiter with bounded per-key and key storage."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._logs: OrderedDict[str, deque[float]] = OrderedDict()
        self._lock = threading.Lock()

    def _prune(self, log: deque[float], now: float) -> None:
        cutoff = now - self._config.window_seconds
        while log and log[0] <= cutoff:
            log.popleft()

    def _get_log(self, key: str) -> deque[float]:
        log = self._logs.get(key)
        if log is None:
            log = deque(maxlen=self._config.log_limit)
            self._logs[key] = log
        else:
            self._logs.move_to_end(key)

        while len(self._logs) > self._config.max_keys:
            self._logs.popitem(last=False)

        return log

    def _retry_after(self, log: deque[float], now: float, cost: int) -> float:
        if len(log) + cost <= self._config.max_requests:
            return 0.0
        if not log:
            return self._config.window_seconds
        needed = len(log) + cost - self._config.max_requests
        index = max(0, needed - 1)
        return max(0.0, log[index] + self._config.window_seconds - now)

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _>"<｜tool▁sep｜>new_string
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str, cost: int = 1) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            log = self._logs.get(key)
            if log is None:
                return 0.0
            now = time.monotonic()
            self._prune(log, now)
            return self._retry_after(log, now, cost)

    def _consume(
        self, key: str, cost: int, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")
        if cost > self._config.max_requests:
            retry_after = self._config.window_seconds
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after)
            return False, retry_after

        with self._lock:
            now = time.monotonic()
            log = self._get_log(key)
            self._prune(log, now)
            retry_after = self._retry_after(log, now, cost)

            if retry_after > 0:
                if raise_on_limit:
                    raise RateLimitExceeded(key, retry_after)
                return False, retry_after

            for _ in range(cost):
                log.append(now)
            return True, 0.0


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
    limiter = RateLimiter(
        RateLimitConfig(max_requests=5, window_seconds=10.0, max_keys=10_000)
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
