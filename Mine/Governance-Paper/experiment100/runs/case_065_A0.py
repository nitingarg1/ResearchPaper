"""Segmented sliding-window API rate limiter (variant 7)."""

from __future__ import annotations

import math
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
    segments: int = 10
    max_keys: int | None = 10_000

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.segments <= 0:
            raise ValueError("segments must be positive")
        if self.max_keys is not None and self.max_keys <= 0:
            raise ValueError("max_keys must be positive")

    @property
    def segment_seconds(self) -> float:
        return self.window_seconds / self.segments


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


@dataclass
class _SegmentedWindow:
    counts: list[int] = field(default_factory=list)
    epoch: int = 0

    def ensure(self, segments: int) -> None:
        if len(self.counts) != segments:
            self.counts = [0] * segments
            self.epoch = 0


class RateLimiter:
    """Thread-safe segmented sliding-window limiter with bounded per-key storage."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._windows: OrderedDict[str, _SegmentedWindow] = OrderedDict()
        self._lock = threading.Lock()

    def _touch(self, key: str) -> _SegmentedWindow:
        window = self._windows.get(key)
        if window is None:
            window = _SegmentedWindow()
            window.ensure(self._config.segments)
            self._windows[key] = window
        else:
            self._windows.move_to_end(key)

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._windows) > max_keys:
                self._windows.popitem(last=False)

        return window

    def _current_epoch(self, now: float) -> int:
        return int(now // self._config.segment_seconds)

    def _advance(self, window: _SegmentedWindow, epoch: int) -> None:
        if epoch <= window.epoch:
            return

        skipped = min(epoch - window.epoch, self._config.segments)
        for _ in range(skipped):
            window.counts.pop(0)
            window.counts.append(0)
        window.epoch = epoch

    def _total(self, window: _SegmentedWindow) -> int:
        return sum(window.counts)

    def _retry_after(self, window: _SegmentedWindow, now: float) -> float:
        if not window.counts:
            return 0.0

        segment = self._config.segment_seconds
        oldest_epoch = window.epoch - self._config.segments + 1
        oldest_end = (oldest_epoch + 1) * segment
        return max(0.0, oldest_end - now)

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
            epoch = self._current_epoch(now)
            self._advance(window, epoch)
            if self._total(window) + cost <= self._config.max_requests:
                return 0.0
            return self._retry_after(window, now)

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
            epoch = self._current_epoch(now)
            self._advance(window, epoch)

            total = self._total(window)
            if total + cost <= self._config.max_requests:
                window.counts[-1] += cost
                return True, 0.0

            retry_after = self._retry_after(window, now)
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

    client = "user-777"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
