"""Dual-window (burst + sustained) API rate limiter (variant 8)."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RateLimitConfig:
    burst_max_requests: int
    burst_window_seconds: float
    sustained_max_requests: int
    sustained_window_seconds: float
    max_keys: int | None = 10_000

    def __post_init__(self) -> None:
        if self.burst_max_requests <= 0:
            raise ValueError("burst_max_requests must be positive")
        if self.burst_window_seconds <= 0:
            raise ValueError("burst_window_seconds must be positive")
        if self.sustained_max_requests <= 0:
            raise ValueError("sustained_max_requests must be positive")
        if self.sustained_window_seconds <= 0:
            raise ValueError("sustained_window_seconds must be positive")
        if self.max_keys is not None and self.max_keys <= 0:
            raise ValueError("max_keys must be positive")

    @classmethod
    def uniform(
        cls,
        max_requests: int,
        window_seconds: float,
        *,
        burst_factor: float = 0.25,
        max_keys: int | None = 10_000,
    ) -> RateLimitConfig:
        burst_window = max(window_seconds * burst_factor, 1.0)
        burst_max = max(1, int(max_requests * burst_factor))
        return cls(
            burst_max_requests=burst_max,
            burst_window_seconds=burst_window,
            sustained_max_requests=max_requests,
            sustained_window_seconds=window_seconds,
            max_keys=max_keys,
        )


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float, *, limit: str) -> None:
        self.key = key
        self.retry_after = retry_after
        self.limit = limit
        super().__init__(
            f"Rate limit exceeded for {key!r} ({limit}); "
            f"retry after {retry_after:.3f}s"
        )


@dataclass
class _WindowCounter:
    count: int = 0
    window_start: float = 0.0

    def advance(self, now: float, window_seconds: float) -> None:
        if now - self.window_start >= window_seconds:
            self.window_start = now
            self.count = 0

    def retry_after(self, now: float, window_seconds: float) -> float:
        if self.count == 0:
            return 0.0
        return max(0.0, (self.window_start + window_seconds) - now)


@dataclass
class _DualWindowState:
    burst: _WindowCounter
    sustained: _WindowCounter

    @classmethod
    def new(cls, now: float) -> _DualWindowState:
        return cls(
            burst=_WindowCounter(window_start=now),
            sustained=_WindowCounter(window_start=now),
        )


class RateLimiter:
    """Thread-safe dual-window limiter: short burst cap + longer sustained cap."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._states: OrderedDict[str, _DualWindowState] = OrderedDict()
        self._lock = threading.Lock()

    def _touch(self, key: str, now: float) -> _DualWindowState:
        state = self._states.get(key)
        if state is None:
            state = _DualWindowState.new(now)
            self._states[key] = state
        else:
            self._states.move_to_end(key)

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._states) > max_keys:
                self._states.popitem(last=False)

        return state

    def _evaluate(
        self, state: _DualWindowState, now: float, cost: int
    ) -> tuple[bool, float, str]:
        cfg = self._config
        state.burst.advance(now, cfg.burst_window_seconds)
        state.sustained.advance(now, cfg.sustained_window_seconds)

        if state.burst.count + cost > cfg.burst_max_requests:
            return (
                False,
                state.burst.retry_after(now, cfg.burst_window_seconds),
                "burst",
            )
        if state.sustained.count + cost > cfg.sustained_max_requests:
            return (
                False,
                state.sustained.retry_after(now, cfg.sustained_window_seconds),
                "sustained",
            )
        return True, 0.0, ""

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _ = self._consume(key, cost, raise_on_limit=False)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        self._consume(key, cost, raise_on_limit=True)

    def retry_after(self, key: str, cost: int = 1) -> float:
        if cost <= 0:
            raise ValueError("cost must be positive")
        with self._lock:
            state = self._states.get(key)
            if state is None:
                return 0.0
            now = time.monotonic()
            allowed, retry_after, _ = self._evaluate(state, now, cost)
            return 0.0 if allowed else retry_after

    def _consume(
        self, key: str, cost: int, *, raise_on_limit: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")

        cfg = self._config
        max_cost = max(cfg.burst_max_requests, cfg.sustained_max_requests)
        if cost > max_cost:
            retry_after = max(cfg.burst_window_seconds, cfg.sustained_window_seconds)
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after, limit="burst")
            return False, retry_after

        with self._lock:
            now = time.monotonic()
            state = self._touch(key, now)
            allowed, retry_after, limit_name = self._evaluate(state, now, cost)
            if allowed:
                state.burst.count += cost
                state.sustained.count += cost
                return True, 0.0
            if raise_on_limit:
                raise RateLimitExceeded(key, retry_after, limit=limit_name)
            return False, retry_after

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._states.clear()
            else:
                self._states.pop(key, None)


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
    limiter = RateLimiter(RateLimitConfig.uniform(max_requests=5, window_seconds=10))

    @rate_limited(limiter, key_func=lambda request: request["client_id"])
    def handle_request(request: dict) -> dict:
        return {"status": "ok", "client_id": request["client_id"]}

    client = "user-888"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(
                f"request {i + 1}: blocked ({exc.limit}), "
                f"retry after {exc.retry_after:.2f}s"
            )
