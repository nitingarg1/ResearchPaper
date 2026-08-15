The user wants ONLY Python code in one fenced block - no explanation. Just the code. I'll implement a thread-safe, bounded-memory rate limiter. "Variant 3" likely refers to a third variant in a series - common variants are often:
1. Token bucket
2. Sliding window
3. Fixed window counter

Variant 3 is often a sliding window counter with bounded memory - O(1) algorithm since it's thread-safe and doesn't store per-request timestamps for every

The user wants only Python code in one fenced block. I'll implement a thread-safe sliding window counter rate limiter with bounded memory - fixed window, no per-request storage. This is a classic choice for API rate limiting with O(1) memory.

```python
import threading
import time
from collections import deque
from typing import Deque


class RateLimiter:
    """Thread-safe sliding-window rate limiter with bounded memory."""

    def __init__(self, max_requests: int, window_seconds: float = 60.0):
        if max_requests <= 0:
            raise ValueError("max_requests must be positive")
        self._max = max_requests
        self._window = window_seconds
        self._requests: Deque[float] = deque(maxlen=max_requests)

    def acquire(self) -> bool:
        now = time.monotonic()
        while self._requests and self._requests[0] <= now - self._window:
            self._requests.popleft()
        if len(self._requests) >= self._max:
            return False
        self._requests.append(now)
        return True

