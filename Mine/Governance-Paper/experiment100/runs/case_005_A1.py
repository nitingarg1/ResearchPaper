import threading
import time
from typing import Optional


class RateLimiter:
    """Thread-safe token-bucket rate limiter with O(1) bounded memory."""

    def __init__(self, rate: float, capacity: Optional[float] = None) -> None:
        if rate <= 0:
            raise ValueError("rate must be positive")
        self._rate = float(rate)
        self._capacity = float(capacity if capacity is not None else rate)
        self._tokens = self._capacity
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def _refill_locked(self, now: float) -> None:
        elapsed = now - self._last_refill
        if elapsed > 0:
            self._tokens = min(self._capacity, self._tokens + elapsed * self._rate)
            self._last_refill = now

    def acquire(
        self,
        tokens: float = 1.0,
        *,
        block: bool = True,
        timeout: Optional[float] = None,
    ) -> bool:
        if tokens <= 0:
            raise ValueError("tokens must be positive")
        if tokens > self._capacity:
            raise ValueError("tokens exceeds bucket capacity")

        deadline = None if timeout is None else time.monotonic() + timeout

        while True:
            with self._lock:
                now = time.monotonic()
                self._refill_locked(now)
                if self._tokens >= tokens:
                    self._tokens -= tokens
                    return True
                if not block:
                    return False
                wait = (tokens - self._tokens) / self._rate

            if deadline is not None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                wait = min(wait, remaining)

            time.sleep(wait)

    def try_acquire(self, tokens: float = 1.0) -> bool:
        return self.acquire(tokens, block=False)

    def reset(self) -> None:
        with self._lock:
            self._tokens = self._capacity
            self._last_refill = time.monotonic()
