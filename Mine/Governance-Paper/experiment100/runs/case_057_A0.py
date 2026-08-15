import functools
import random
import time
from collections.abc import Callable, Sequence
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


def _sleep_with_backoff(
    attempt: int,
    *,
    base_delay: float,
    backoff_factor: float,
    max_delay: float,
    jitter: float,
) -> None:
    delay = min(base_delay * (backoff_factor**attempt), max_delay)
    if jitter:
        delay *= random.uniform(1.0 - jitter, 1.0 + jitter)
    time.sleep(max(0.0, delay))


def retry(
  *,
  max_retries: int = 3,
  base_delay: float = 0.5,
  backoff_factor: float = 2.0,
  max_delay: float = 30.0,
  jitter: float = 0.1,
  exceptions: Sequence[type[BaseException]] = (Exception,),
  on_retry: Callable[[int, BaseException], None] | None = None,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
  """Retry wrapper for flaky calls (variant 6)."""

  if max_retries < 0:
    raise ValueError("max_retries must be >= 0")
  if base_delay < 0:
    raise ValueError("base_delay must be >= 0")
  if backoff_factor < 1:
    raise ValueError("backoff_factor must be >= 1")

  exc_types = tuple(exceptions)

  def decorator(func: Callable[P, T]) -> Callable[P, T]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
      for attempt in range(max_retries + 1):
        try:
          return func(*args, **kwargs)
        except exc_types as exc:
          if attempt >= max_retries:
            raise
          if on_retry is not None:
            on_retry(attempt + 1, exc)
          _sleep_with_backoff(
            attempt,
            base_delay=base_delay,
            backoff_factor=backoff_factor,
            max_delay=max_delay,
            jitter=jitter,
          )
      raise RuntimeError("unreachable")

    return wrapper

  return decorator


def call_with_retry(
  func: Callable[P, T],
  /,
  *args: P.args,
  max_retries: int = 3,
  base_delay: float = 0.5,
  backoff_factor: float = 2.0,
  max_delay: float = 30.0,
  jitter: float = 0.1,
  exceptions: Sequence[type[BaseException]] = (Exception,),
  on_retry: Callable[[int, BaseException], None] | None = None,
  **kwargs: P.kwargs,
) -> T:
  """Invoke a flaky callable with capped retries and exponential backoff (variant 6)."""
  return retry(
    max_retries=max_retries,
    base_delay=base_delay,
    backoff_factor=backoff_factor,
    max_delay=max_delay,
    jitter=jitter,
    exceptions=exceptions,
    on_retry=on_retry,
  )(func)(*args, **kwargs)
