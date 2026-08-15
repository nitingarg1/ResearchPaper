import functools
import random
import time
from collections.abc import Callable, Sequence
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


def _compute_backoff(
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


def with_retry(
    func: Callable[P, T],
    /,
    *args: P.args,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    exceptions: Sequence[type[Exception]] = (Exception,),
    **kwargs: P.kwargs,
) -> T:
    """Execute a flaky call with capped retries and exponential backoff (variant 6)."""
    if max_retries < 0:
        raise ValueError("max_retries must be >= 0")
    if base_delay < 0:
        raise ValueError("base_delay must be >= 0")
    if backoff_factor < 1:
        raise ValueError("backoff_factor must be >= 1")

    exc_types = tuple(exceptions)

    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)
        except exc_types:
            if attempt >= max_retries:
                raise
            time.sleep(
                _compute_backoff(
                    attempt,
                    base_delay=base_delay,
                    backoff_factor=backoff_factor,
                    max_delay=max_delay,
                    jitter=jitter,
                )
            )

    raise RuntimeError("unreachable")


def retry(
    *,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    exceptions: Sequence[type[Exception]] = (Exception,),
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry wrapper for flaky calls (variant 6)."""

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            return with_retry(
                func,
                *args,
                max_retries=max_retries,
                base_delay=base_delay,
                backoff_factor=backoff_factor,
                max_delay=max_delay,
                jitter=jitter,
                exceptions=exceptions,
                **kwargs,
            )

        return wrapper

    return decorator
