import functools
import time
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


def retry(
    max_retries: int = 3,
    *,
    initial_delay: float = 0.5,
    max_delay: float = 30.0,
    backoff_multiplier: float = 2.0,
    retry_on: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry wrapper for flaky calls (variant 3)."""
    if max_retries < 0:
        raise ValueError("max_retries must be >= 0")

    def decorator(fn: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            for attempt in range(max_retries + 1):
                try:
                    return fn(*args, **kwargs)
                except retry_on:
                    if attempt == max_retries:
                        raise
                    delay = min(
                        initial_delay * (backoff_multiplier ** attempt),
                        max_delay,
                    )
                    time.sleep(delay)

            raise RuntimeError("unreachable")

        return wrapper

    return decorator


@retry(max_retries=4, initial_delay=0.25, backoff_multiplier=2.0)
def flaky_call() -> str:
    ...
