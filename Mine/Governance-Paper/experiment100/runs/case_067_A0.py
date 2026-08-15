import functools
import random
import time
from collections.abc import Callable, Iterator, Sequence
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


def _exponential_backoff(
    max_retries: int,
    *,
    base_delay: float,
    backoff_factor: float,
    max_delay: float,
    jitter: float,
) -> Iterator[float]:
    """Yield sleep durations for each retry attempt (capped exponential backoff)."""
    delay = base_delay
    for attempt in range(max_retries):
        sleep_for = min(delay, max_delay)
        if jitter:
            sleep_for = random.uniform(0.0, sleep_for * (1.0 + jitter))
        yield sleep_for
        delay = min(delay * backoff_factor, max_delay)
        _ = attempt  # attempt index available for future hooks


def run_with_retry(
    func: Callable[P, T],
    /,
    *args: P.args,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    exceptions: Sequence[type[BaseException]] = (Exception,),
    before_sleep: Callable[[int, BaseException, float], None] | None = None,
    **kwargs: P.kwargs,
) -> T:
    """Invoke a flaky callable with capped retries and exponential backoff (variant 7)."""
    if max_retries < 0:
        raise ValueError("max_retries must be >= 0")
    if base_delay < 0:
        raise ValueError("base_delay must be >= 0")
    if backoff_factor < 1:
        raise ValueError("backoff_factor must be >= 1")

    exc_types = tuple(exceptions)
    backoff = _exponential_backoff(
        max_retries,
        base_delay=base_delay,
        backoff_factor=backoff_factor,
        max_delay=max_delay,
        jitter=jitter,
    )

    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)
        except exc_types as exc:
            if attempt >= max_retries:
                raise
            sleep_for = next(backoff)
            if before_sleep is not None:
                before_sleep(attempt + 1, exc, sleep_for)
            time.sleep(sleep_for)

    raise RuntimeError("unreachable")


def retry(
    *,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    exceptions: Sequence[type[BaseException]] = (Exception,),
    before_sleep: Callable[[int, BaseException, float], None] | None = None,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry wrapper for flaky calls (variant 7)."""

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            return run_with_retry(
                func,
                *args,
                max_retries=max_retries,
                base_delay=base_delay,
                backoff_factor=backoff_factor,
                max_delay=max_delay,
                jitter=jitter,
                exceptions=exceptions,
                before_sleep=before_sleep,
                **kwargs,
            )

        return wrapper

    return decorator
