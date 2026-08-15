"""Token-bucket rate limiter for API requests."""

from __future__ import annotations

import threading
import time
from collections import defaultdict
from dataclasses import dataclass
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass
class RateLimitConfig:
    """Maximum requests allowed per time window."""

    max_requests: int
    window_seconds: float

    def __post_init__(self) -> None:
        if self.max_requests <= 0:
            raise ValueError("max_requests must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")


class RateLimitExceeded(Exception):
    """Raised when a client exceeds its allowed request rate."""

    def __init__(self, key: str, retry_after: float) -> None:
        self.key = key
        self.retry_after = retry_after
        super().__init__(
            f"Rate limit exceeded for {key!r}; retry after {retry_after:.3f}s"
        )


class TokenBucket:
    """Thread-safe token bucket for a single client key."""

    def __init__(self, max_tokens: float, refill_rate: float) -> None:
        self._max_tokens = max_tokens
        self._refill_rate = refill_rate
        self._tokens = max_tokens
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def _refill(self, now: float) -> None:
        elapsed = now - self._last_refill
        if elapsed <= 0:
            return
        self._tokens = min(self._max_tokens, self._tokens + elapsed * self._refill_rate)
        self._last_refill = now

    def consume(self, tokens: float = 1.0) -> tuple[bool, float]:
        """Try to consume tokens. Returns (allowed, retry_after_seconds)."""
        with self._lock:
            now = time.monotonic()
            self._refill(now)

            if self._tokens >= tokens:
                self._tokens -= tokens
                return True, 0.0

            deficit = tokens - self._tokens
            retry_after = deficit / self._refill_rate
            return False, retry_after


class RateLimiter:
  """API rate limiter keyed by client identifier (IP, API key, user id, etc.)."""

    def __init__(self, config: RateLimitConfig) -> None:
        self._config = config
        self._buckets: dict[str, TokenBucket] = defaultdict(self._new_bucket)
        self._lock = threading.Lock()

    def _new_bucket(self) -> TokenBucket:
        refill_rate = self._config.max_requests / self._config.window_seconds
        return TokenBucket(
            max_tokens=float(self._config.max_requests),
            refill_rate=refill_rate,
        )

    def allow(self, key: str, cost: float = 1.0) -> bool:
        """Return True if the request is allowed."""
        allowed, _ = self._buckets[key].consume(cost)
        return allowed

    def check(self, key: str, cost: float = 1.0) -> None:
        """Raise RateLimitExceeded if the request is not allowed."""
        allowed, retry_after = self._buckets[key].consume(cost)
        if not allowed:
            raise RateLimitExceeded(key, retry_after)

    def retry_after(self, key: str, cost: float = 1.0) -> float:
        """Seconds to wait before retrying without consuming a token."""
        bucket = self._buckets[key]
        with bucket._lock:
            now = time.monotonic()
            bucket._refill(now)
            if bucket._tokens >= cost:
                return 0.0
            return (cost - bucket._tokens) / bucket._refill_rate


def rate_limited(
    limiter: RateLimiter,
    key_func: Callable[..., str],
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator that enforces rate limits on a callable."""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        def wrapper(*args, **kwargs) -> T:
            key = key_func(*args, **kwargs)
            limiter.check(key)
            return func(*args, **kwargs)

        return wrapper

    return decorator


# --- Example usage ---

if __name__ == "__main__":
    limiter = RateLimiter(RateLimitConfig(max_requests=5, window_seconds=10))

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
