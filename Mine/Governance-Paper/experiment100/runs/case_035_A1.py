"""Thread-safe, memory-bounded API rate limiter (sliding window counter)."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Callable, Optional, TypeVar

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


class RateLimiter:
  """
  Sliding-window counter limiter.

  Memory use is O(1): only current/previous window counters and timestamps.
  Thread-safe via an internal lock.
  """

  def __init__(self, max_requests: int, window_seconds: float) -> None:
    self._config = RateLimitConfig(max_requests, window_seconds)
    self._lock = threading.Lock()
    self._window_start = 0.0
    self._current_count = 0
    self._previous_count = 0

  @property
  def max_requests(self) -> int:
    return self._config.max_requests

  @property
  def window_seconds(self) -> float:
    return self._config.window_seconds

  def _reset_window_if_needed(self, now: float) -> None:
    window = self._config.window_seconds
    elapsed = now - self._window_start

    if elapsed >= 2 * window:
      self._previous_count = 0
      self._current_count = 0
      self._window_start = now
      return

    if elapsed >= window:
      self._previous_count = self._current_count
      self._current_count = 0
      self._window_start += window

  def _estimated_count(self, now: float) -> float:
    window = self._config.window_seconds
    elapsed_in_window = now - self._window_start
    previous_weight = max(0.0, 1.0 - elapsed_in_window / window)
    return self._previous_count * previous_weight + self._current_count

  def try_acquire(self, tokens: int = 1) -> bool:
    if tokens <= 0:
      raise ValueError("tokens must be positive")

    with self._lock:
      now = time.monotonic()
      self._reset_window_if_needed(now)

      if self._estimated_count(now) + tokens > self._config.max_requests:
        return False

      self._current_count += tokens
      return True

  def acquire(
    self,
    tokens: int = 1,
    timeout: Optional[float] = None,
  ) -> bool:
    deadline = None if timeout is None else time.monotonic() + timeout

    while True:
      if self.try_acquire(tokens):
        return True

      if timeout is not None and time.monotonic() >= deadline:
        return False

      time.sleep(min(0.01, self._config.window_seconds / self.max_requests))

  def time_until_available(self, tokens: int = 1) -> float:
    if tokens <= 0:
      raise ValueError("tokens must be positive")

    with self._lock:
      now = time.monotonic()
      self._reset_window_if_needed(now)

      estimated = self._estimated_count(now)
      if estimated + tokens <= self._config.max_requests:
        return 0.0

      overflow = (estimated + tokens) - self._config.max_requests
      return min(self._config.window_seconds, overflow * self._config.window_seconds / self.max_requests)

  def __call__(self, func: Callable[..., T]) -> Callable[..., T]:
    def wrapper(*args, **kwargs) -> T:
      if not self.acquire():
        raise RuntimeError("rate limit exceeded")
      return func(*args, **kwargs)

    return wrapper


class KeyedRateLimiter:
  """
  Per-key limiters with bounded memory via LRU eviction.

  Stores at most `max_keys` limiter instances.
  """

  def __init__(
    self,
    max_requests: int,
    window_seconds: float,
    max_keys: int = 10_000,
  ) -> None:
    if max_keys <= 0:
      raise ValueError("max_keys must be positive")

    self._config = RateLimitConfig(max_requests, window_seconds)
    self._max_keys = max_keys
    self._lock = threading.Lock()
    self._limiters: dict[str, RateLimiter] = {}
    self._order: list[str] = []

  def _get_limiter(self, key: str) -> RateLimiter:
    limiter = self._limiters.get(key)
    if limiter is not None:
      if key in self._order:
        self._order.remove(key)
      self._order.append(key)
      return limiter

    limiter = RateLimiter(self._config.max_requests, self._config.window_seconds)
    self._limiters[key] = limiter
    self._order.append(key)

    while len(self._order) > self._max_keys:
      oldest = self._order.pop(0)
      self._limiters.pop(oldest, None)

    return limiter

  def try_acquire(self, key: str, tokens: int = 1) -> bool:
    with self._lock:
      return self._get_limiter(key).try_acquire(tokens)

  def acquire(self, key: str, tokens: int = 1, timeout: Optional[float] = None) -> bool:
    with self._lock:
      limiter = self._get_limiter(key)

    return limiter.acquire(tokens=tokens, timeout=timeout)
