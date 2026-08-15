import functools
import random
import time
from typing import Callable, TypeVar, Tuple, Type

T = TypeVar("T")


def retry(
    *,
    max_retries: int = 3,
    base_delay: float = 0.5,
    max_delay: float = 30.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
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
                    delay = min(base_delay * (exponential_base ** attempt), max_delay)
                    if jitter:
                        delay *= 0.5 + random.random()
                    time.sleep(delay)
                    attempt += 1

        return wrapper

    return decorator
