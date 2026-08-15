import functools
import random
import time
from collections.abc import Callable, Sequence
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


def _backoff_delay(
    attempt: int,
    *,
    base_delay: float,
    backoff_factor: float,
    max_delay: float,
    jitter: float,
) -> float:
    delay = min(base_delay * (backoff_factor**attempt), max_delay)
    if jitter:
        delay += random.uniform(0, jitter * delay)
    return delay


def retry(
    *,
    max_attempts: int = 4,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    exceptions: Sequence[type[Exception]] = (Exception,),
    on_retry: Callable[[int, Exception], None] | None = None,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry wrapper for flaky calls (variant 5)."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    if base_delay < 0:
        raise ValueError("base_delay must be >= 0")
    if backoff_factor < 1:
        raise ValueError("backoff_factor must be >= 1")

    exc_types = tuple(exceptions)

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exc_types as exc:
                    if attempt >= max_attempts:
                        raise
                    if on_retry is not None:
                        on_retry(attempt, exc)
                    time.sleep(
                        _backoff_delay(
                            attempt - 1,
                            base_delay=base_delay,
                            backoff_factor=backoff_factor,
                            max_delay=max_delay,
                            jitter=jitter,
                        )
                    )
            raise RuntimeError("unreachable")

        return wrapper

    return decorator
