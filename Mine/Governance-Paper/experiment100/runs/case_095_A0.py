"""Sharded sliding-window counter API rate limiter (variant 10)."""

from __future__ import annotations

import hashlib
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
    max_keys: int | None = 10_000
    shard_count: int = 16

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.max_keys is not None and self.max_keys <= 0:
            raise ValueError("max_keys must be positive")
        if self.shard_count <= 0:
            raise ValueError("shard_count must be positive")


class RateLimitExceeded(Exception):
    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


@dataclass
class _WindowState:
    count: int = 0
    window_start: float = 0.0
    previous_count: int = 0
    previous_window_start: float = 0.0

    def snapshot(self, now: float, window_seconds: float) -> tuple[int, float]:
        if now - self.window_start >= window_seconds:
            if now - self.previous_window_start >= window_seconds:
                self.previous_count = 0
                self.previous_window_start = self.window_start
            else:
                self.previous_count = self.count
                self.previous_window_start = self.window_start
            self.count = 0
            self.window_start = now

        elapsed = now - self.window_start
        if elapsed <= 0:
            return self.count, 0.0

        weight = 1.0 - (elapsed / window_seconds)
        estimate = self.previous_count * weight + self.count
        retry_after = max(0.0, (self.window_start + window_seconds) - now)
        return int(estimate) + 1, retry_after


@dataclass
class _Shard:
    lock: threading.Lock = field(default_factory=threading.Lock)
    keys: OrderedDict[str, _WindowState] = field(default_factory=OrderedDict)


class RateLimiter:
    """Thread-safe, memory-bounded limiter with per-shard locking."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._shards = [_Shard() for _ in range(config.shard_count)]

    def _shard_for(self, key: str) -> _Shard:
        digest = hashlib.blake2b(key.encode("utf-8"), digest_size=8).digest()
        shard_id = int.from_bytes(digest, "big") % self._config.shard_count
        return self._shards[shard_id]

    def _touch(self, shard: _Shard, key: str, now: float) -> _WindowState:
        state = shard.keys.get(key)
        if state is None:
            state = _WindowState(window_start=now, previous_window_start=now)
            shard.keys[key] = state
        else:
            shard.keys.move_to_end(key)

        max_keys = self._config.max_keys
        if max_keys is not None:
            per_shard_limit = max(1, max_keys // self._config.shard_count)
            while len(shard.keys) > per_shard_limit:
                shard.keys.popitem(last=False)

        return state

    def _evaluate(
        self, key: str, cost: int, *, consume: bool
    ) -> tuple[bool, float]:
        if cost <= 0:
            raise ValueError("cost must be positive")
        if cost > self._config.max_requests:
            return False, self._config.window_seconds

        shard = self._shard_for(key)
        with shard.lock:
            now = time.monotonic()
            state = self._touch(shard, key, now)
            estimate, retry_after = state.snapshot(now, self._config.window_seconds)

            if estimate > self._config.max_requests:
                return False, retry_after

            if consume:
                state.count += cost
            return True, 0.0

    def allow(self, key: str, cost: int = 1) -> bool:
        allowed, _ = self._evaluate(key, cost, consume=True)
        return allowed

    def check(self, key: str, cost: int = 1) -> None:
        allowed, retry_after = self._evaluate(key, cost, consume=True)
        if not allowed:
            raise RateLimitExceeded(key, retry_after)

    def retry_after(self, key: str, cost: int = 1) -> float:
        _, retry_after = self._evaluate(key, cost, consume=False)
        return retry_after

    def reset(self, key: str | None = None) -> None:
        if key is None:
            for shard in self._shards:
                with shard.lock:
                    shard.keys.clear()
            return

        shard = self._shard_for(key)
        with shard.lock:
            shard.keys.pop(key, None)


def rate_limited(
    limiter: RateLimiter,
    key_func: Callable[..., str],
    *,
    cost: int = 1,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        def wrapper(*args, **kwargs) -> T:
            key = key_func(*args, **kwargs)
            limiter.check(key, cost=cost)
            return func(*args, **kwargs)

        return wrapper

    return decorator


if __name__ == "__main__":
    limiter = RateLimiter(
        RateLimitConfig(max_requests=5, window_seconds=10.0, shard_count=8)
    )

    @rate_limited(limiter, key_func=lambda request: request["client_id"])
    def handle_request(request: dict) -> dict:
        return {"status": "ok", "client_id": request["client_id"]}

    client = "user-42"
    for i in range(8):
        req = {"client_id": client}
        try:
            print(f"request {i + 1}: {handle_request(req)}")
        except RateLimitExceeded as exc:
            print(
                f"request {i + 1}: blocked, retry after {exc.retry_after:.2f}s"
            )
