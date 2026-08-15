"""EWMA (exponential weighted moving average) API rate limiter (variant 9)."""

from __future__ import annotations

import math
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

    @property
    def decay_tau(self) -> float:
        """Time constant so EWMA approximates a sliding window."""
        return self.window_seconds / math.log(2.0)


@dataclass
class _EwmaState:
    load: float = 0.0
    last_mono: float = 0.0

    def decay_to(self, now: float, tau: float) -> None:
        if self.last_mono <= 0.0:
            self.last_mono = now
            return
        elapsed = now - self.last_mono
        if elapsed > 0.0:
            self.load *= math.exp(-elapsed / tau)
            self.last_mono = now


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


class RateLimiter:
    """Thread-safe EWMA limiter with O(1) per-key state and LRU key eviction."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._states: OrderedDict[str, _EwmaState] = OrderedDict()
        self._lock = threading.Lock()

    def _touch(self, key: str) -> _EwmaState:
        state = self._states.get(key)
        if state is None:
            state = _EwmaState()
            self._states[key] = state
        else:
            self._states.move_to_end(key)

        max_keys = self._config.max_keys
        if max_keys is not None:
            while len(self._states) > max_keys:
                self._states.popitem(last=False)

        return state

    def _retry_after(self, load: float, cost: float, tau: float) -> float:
        limit = float(self._config.max_requests)
        if load + cost <= limit:
            return 0.0
        if load <= 0.0:
            return 0.0
        # Solve load * e^(-t/tau) + cost <= limit for t.
        budget = limit - cost
        if budget <= 0.0:
            return tau
        ratio = budget / load
        if ratio <= 0.0:
            return tau
        return max(0.0, -tau * math.log(ratio))

    def allow(self, key: str, *, cost: float = 1.0) -> bool:
        if cost <= 0.0:
            raise ValueError("cost must be positive")
        allowed, _ = self._evaluate(key, cost, consume=True)
        return allowed

    def check(self, key: str, *, cost: float = 1.0) -> None:
        if cost <= 0.0:
            raise ValueError("cost must be positive")
        allowed, retry_after = self._evaluate(key, cost, consume=True)
        if not allowed:
            raise RateLimitExceeded(key, retry_after)

    def retry_after(self, key: str, *, cost: float = 1.0) -> float:
        if cost <= 0.0:
            raise ValueError("cost must be positive")
        _, retry_after = self._evaluate(key, cost, consume=False)
        return retry_after

    def _evaluate(
        self, key: str, cost: float, *, consume: bool
    ) -> tuple[bool, float]:
        now = time.monotonic()
        tau = self._config.decay_tau
        limit = float(self._config.max_requests)

        with self._lock:
            state = self._touch(key)
            state.decay_to(now, tau)
            projected = state.load + cost
            if projected > limit:
                retry_after = self._retry_after(state.load, cost, tau)
                return False, retry_after
            if consume:
                state.load = projected
            return True, 0.0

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
    cost: float = 1.0,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        def wrapper(*args: object, **kwargs: object) -> T:
            key = key_func(*args, **kwargs)
            limiter.check(key, cost=cost)
            return func(*args, **kwargs)

        return wrapper

    return decorator


if __name__ == "__main__":
    limiter = RateLimiter(RateLimitConfig(max_requests=5, window_seconds=10.0))

    @rate_limited(limiter, key_func=lambda request: request["client_id"])
    def handle_request(request: dict) -> dict:
        return {"status": "ok", "client_id": request["client_id"]}

    client = "user-123"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s")
