import functools
import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")


@dataclass(frozen=True)
class RetryConfig:
    max_retries: int = 3
    base_delay: float = 0.5
    backoff_factor: float = 2.0
    max_delay: float = 30.0
    exceptions: tuple[type[BaseException], ...] = (Exception,)

    def __post_init__(self) -> None:
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if self.base_delay < 0:
            raise ValueError("base_delay must be >= 0")
        if self.backoff_factor < 1:
            raise ValueError("backoff_factor must be >= 1")

    def backoff_delays(self) -> Iterable[float]:
        """Yield capped exponential backoff delays between attempts (variant 10)."""
        delay = self.base_delay
        for _ in range(self.max_retries):
            yield min(delay, self.max_delay)
            delay = min(delay * self.backoff_factor, self.max_delay)


def call_with_retry(
    func: Callable[P, T],
    /,
    *args: P.args,
    config: RetryConfig | None = None,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    exceptions: Sequence[type[BaseException]] = (Exception,),
    **kwargs: P.kwargs,
) -> T:
    """Invoke a flaky callable with capped retries and exponential backoff (variant 10)."""
    cfg = config or RetryConfig(
        max_retries=max_retries,
        base_delay=base_delay,
        backoff_factor=backoff_factor,
        max_delay=max_delay,
        exceptions=tuple(exceptions),
    )

    delays = iter(cfg.backoff_delays())
    for attempt in range(cfg.max_retries + 1):
        try:
            return func(*args, **kwargs)
        except cfg.exceptions:
            if attempt >= cfg.max_retries:
                raise
            time.sleep(next(delays))

    raise RuntimeError("unreachable")


def retry(
    *,
    config: RetryConfig | None = None,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    exceptions: Sequence[type[BaseException]] = (Exception,),
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Retry wrapper for flaky calls (variant 10)."""
    cfg = config or RetryConfig(
        max_retries=max_retries,
        base_delay=base_delay,
        backoff_factor=backoff_factor,
        max_delay=max_delay,
        exceptions=tuple(exceptions),
    )

    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            return call_with_retry(func, *args, config=cfg, **kwargs)

        return wrapper

    return decorator
