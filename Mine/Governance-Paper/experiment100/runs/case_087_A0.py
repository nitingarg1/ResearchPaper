import functools
import random
import time
from collections.abc import Callable, Sequence
from typing import NamedTuple, ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


class RetrySpec(NamedTuple):
    max_retries: int = 3
    base_delay: float = 0.5
    backoff_factor: float = 2.0
    max_delay: float = 30.0
    jitter: float = 0.1
    exceptions: tuple[type[BaseException], ...] = (Exception,)

    def __post_init__(self) -> None:
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if self.base_delay < 0:
            raise ValueError("base_delay must be >= 0")
        if self.backoff_factor < 1:
            raise ValueError("backoff_factor must be >= 1")

    def sleep_before_retry(self, attempt: int) -> None:
        """Sleep with capped exponential backoff and optional jitter."""
        delay = min(self.base_delay * (self.backoff_factor**attempt), self.max_delay)
        if self.jitter:
            delay *= random.uniform(1.0 - self.jitter, 1.0 + self.jitter)
        time.sleep(max(0.0, delay))


def call_with_retry(
    func: Callable[P, T],
    /,
    *args: P.args,
    spec: RetrySpec | None = None,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    exceptions: Sequence[type[BaseException]] = (Exception,),
    **kwargs: P.kwargs,
) -> T:
    """Invoke a flaky callable with capped retries and exponential backoff (variant 9)."""
    cfg = spec or RetrySpec(
        max_retries=max_retries,
        base_delay=base_delay,
        backoff_factor=backoff_factor,
        max_delay=max_delay,
        jitter=jitter,
        exceptions=tuple(exceptions),
    )

    for attempt in range(cfg.max_retries + 1):
        try:
            return func(*args, **kwargs)
        except cfg.exceptions:
            if attempt >= cfg.max_retries:
                raise
            cfg.sleep_before_retry(attempt)

    raise RuntimeError("unreachable")


def retry(
    *,
    spec: RetrySpec | None = None,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    exceptions: Sequence[type[BaseException]] = (Exception,),
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry wrapper for flaky calls (variant 9)."""
    cfg = spec or RetrySpec(
        max_retries=max_retries,
        base_delay=base_delay,
        backoff_factor=backoff_factor,
        max_delay=max_delay,
        jitter=jitter,
        exceptions=tuple(exceptions),
    )

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            return call_with_retry(func, *args, spec=cfg, **kwargs)

        return wrapper

    return decorator
