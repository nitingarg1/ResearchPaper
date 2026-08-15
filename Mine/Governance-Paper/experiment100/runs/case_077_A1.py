import functools
import random
import time
from typing import Callable, Iterable, Optional, Tuple, Type, TypeVar

T = TypeVar("T")


def retry(
    *,
    max_retries: int = 3,
    backoff_base: float = 0.5,
    backoff_factor: float = 2.0,
    backoff_max: float = 30.0,
    jitter: float = 0.1,
    exceptions: Tuple[Type[BaseException], ...] = (Exception,),
    on_retry: Optional[Callable[[int, BaseException, float], None]] = None,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
  """Retry a flaky call with capped attempts and exponential backoff."""
  if max_retries < 0:
    raise ValueError("max_retries must be >= 0")

  def decorator(func: Callable[..., T]) -> Callable[..., T]:
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> T:
      attempt = 0
      while True:
        try:
          return func(*args, **kwargs)
        except exceptions as exc:
          if attempt >= max_retries:
            raise

          delay = min(backoff_base * (backoff_factor ** attempt), backoff_max)
          if jitter:
            delay *= 1 + random.uniform(-jitter, jitter)

          if on_retry:
            on_retry(attempt + 1, exc, delay)

          time.sleep(max(0.0, delay))
          attempt += 1

    return wrapper

  return decorator


def retry_call(
  func: Callable[..., T],
  *args,
  max_retries: int = 3,
  backoff_base: float = 0.5,
  backoff_factor: float = 2.0,
  backoff_max: float = 30.0,
  jitter: float = 0.1,
  exceptions: Tuple[Type[BaseException], ...] = (Exception,),
  on_retry: Optional[Callable[[int, BaseException, float], None]] = None,
  **kwargs,
) -> T:
  """Call a flaky function once with capped retries and exponential backoff."""
  wrapped = retry(
    max_retries=max_retries,
    backoff_base=backoff_base,
    backoff_factor=backoff_factor,
    backoff_max=backoff_max,
    jitter=jitter,
    exceptions=exceptions,
    on_retry=on_retry,
  )(func)
  return wrapped(*args, **kwargs)
