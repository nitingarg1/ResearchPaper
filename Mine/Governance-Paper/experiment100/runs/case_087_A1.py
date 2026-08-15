import functools
import random
import time
from collections.abc import Callable, Iterator, Sequence
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


def _backoff_delays(
    max_retries: int,
    *,
    initial_delay: float,
    backoff_factor: float,
    max_delay: float,
    jitter: float,
) -> Iterator[float]:
    """Yield sleep durations between retry attempts (variant 9)."""
    delay = initial_delay
    for _ in range(max_retries):
        sleep_for = min(delay, max_delay)
        if jitter:
            sleep_for *= random.uniform(1.0 - jitter, 1.0 + jitter)
        yield max(0.0, sleep_for)
        delay = min(delay * backoff_factor, max_delay)


def call_with_retry(
    func: Callable[P, T],
    /,
    *args: P.args,
    max_retries: int = 3,
    initial_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    retry_on: Sequence[type[BaseException]] = (Exception,),
    **kwargs: P.kwargs,
) -> T:
    """Invoke a flaky callable with capped retries and exponential backoff (variant 9)."""
    if max_retries < 0:
        raise ValueError("max_retries must be >= 0")
    if initial_delay < 0:
        raise ValueError("initial_delay must be >= 0")
    if backoff_factor < 1:
        raise ValueError("backoff_factor must be >= 1")

    exc_types = tuple(retry_on)
    delays = _backoff_delays(
        max_retries,
        initial_delay=initial_delay,
        backoff_factor=backoff_factor,
        max_delay=max_delay,
        jitter=jitter,
    )

    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)
        except exc_types:
            if attempt >= max_retries:
                raise
            time.sleep(next(delays))

    raise RuntimeError("unreachable")


def retry(
    *,
    max_retries: int = 3,
    initial_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    retry_on: Sequence[type[BaseException]] = (Exception,),
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry wrapper for flaky calls (variant 9)."""

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            return call_with_retry(
                func,
                *args,
                max_retries=max_retries,
                initial_delay=initial_delay,
                backoff_factor=backoff_factor,
                max_delay=max_delay,
                jitter=jitter,
                retry_on=retry_on,
                **kwargs,
            )

        return wrapper

    return decorator
