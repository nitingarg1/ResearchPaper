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
    retry_on: Tuple[Type[BaseException], ...] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    if max_retries < 0:
        raise ValueError("max_retries must be >= 0")

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> T:
            attempt = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except retry_on as exc:
                    if attempt >= max_retries:
                        raise

                    delay = min(backoff_base * (backoff_factor ** attempt), backoff_max)
                    if jitter:
                        delay *= 1 + random.uniform(-jitter, jitter)

                    time.sleep(max(delay, 0))
                    attempt += 1

        return wrapper

    return decorator


@retry(max_retries=5, backoff_base=0.25, backoff_factor=2.0)
def flaky_call() -> str:
    import random

    if random.random() < 0.7:
        raise ConnectionError("transient failure")
    return "ok"
