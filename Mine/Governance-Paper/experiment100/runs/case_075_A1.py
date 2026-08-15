"""Ring-buffer sliding-window API rate limiter (variant 8)."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RateLimitConfig:
    max_requests: int
    window_seconds: float
    slots: int = 60
    max_keys: int | None = 10_000

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.slots <= 0:
            raise ValueError("slots must be positive")
        if self.max_keys is not None and self.max_keys <= 0:
            raise ValueError("max_keys must be positive")

    @property
    def slot_seconds(self) -> float:
        return self.window_seconds / self.slots


@dataclass
class _RingWindow:
    counts: list[int] = field(default_factory=list)
    head: int = 0
    epoch: int = 0

    def ensure(self, slots: int) -> None:
        if len(self.counts) != slots:
            self.counts = [0] * slots
            self.head = 0
            self.epoch = 0

    def advance(self, target_epoch: int, slots: int) -> None:
        if target_epoch <= self.epoch:
            return
        skipped = min(target_epoch - self.epoch, slots)
        for _ in range(skipped):
            self.counts[self.head] = 0
            self.head = (self.head + 1) % slots
        self.epoch = target_epoch

    def total(self) -> int:
        return sum(self.counts)

    def add(self, cost: int) -> None:
        tail = (self.head - 1) % len(self.counts)
        self.counts[tail] += cost

    def oldest_slot_end(self, slot_seconds: float) -> float:
        oldest_epoch = self.epoch - len(self.counts) + 1
        return (oldest_epoch + 1) * slot_seconds


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


class RateLimiter:
    """Thread-safe sliding-window limiter backed by an explicit ring buffer."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._windows: OrderedDict[str, _RingWindow] = OrderedDict()
        self._lock = threading.Lock()

    def _touch(self, key: str) -> _RingWindow:
        window = self._windows.get(key)
        if window is None:
            window = _RingWindow()
            window.ensure(self._config.slots)
            self._windows[key] = window
        else:
            self._windows.move_to_end(key)

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._windows) > max_keys:
                self._windows.popitem(last=False)

        return window

    def _epoch(self, now: float) -> int:
        return int(now // self._config.slot_seconds)

    def _retry_after(self, window: _RingWindow, now: float, cost: int) -> float:
        if window.total() + cost <= self._config.max_requests:
            return 0.0
        return max(0.0, window.oldest_slot_end(self._config.slot_seconds) - now)

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str, cost: int = 1) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            window = self._windows.get(key)
            if window is None:
                return 0.0
            now = time.monotonic()
            window.advance(self._epoch(now), self._config.slots)
            return self._retry_after(window, now, cost)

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
            window = self._touch(key)
            window.advance(self._epoch(now), self._config.slots)

            if window.total() + cost <= self._config.max_requests:
                window.add(cost)
                return True, 0.0

            retry_after = self._retry_after(window, now, cost)
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after)
            return False, retry_after

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._windows.clear()
            else:
                self._windows.pop(key, None)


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

    client = "user-888"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
