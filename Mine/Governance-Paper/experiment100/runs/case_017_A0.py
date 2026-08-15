import functools
import random
import time
from dataclasses import dataclass
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RetryConfig:
    max_retries: int = 3
    base_delay: float = 0.5
    max_delay: float = 30.0
    backoff_factor: float = 2.0
    jitter: float = 0.1
    exceptions: tuple[type[BaseException], ...] = (Exception,)

    def __post_init__(self) -> None:
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if self.base_delay < 0:
            raise ValueError("base_delay must be >= 0")
        if self.backoff_factor < 1:
            raise ValueError("backoff_factor must be >= 1")


def retry(
    func: Callable[..., T] | None = None,
    *,
    config: RetryConfig | None = None,
    max_retries: int = 3,
    base_delay: float = 0.5,
    max_delay: float = 30.0,
    backoff_factor: float = 2.0,
    jitter: float = 0.1,
    exceptions: Iterable[type[BaseException]] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]] | Callable[..., T]:
    """Retry wrapper for flaky calls (variant 2)."""

    cfg = config or RetryConfig(
        max_retries=max_retries,
        base_delay=base_delay,
        max_delay=max_delay,
        backoff_factor=backoff_factor,
        jitter=jitter,
        exceptions=tuple(exceptions),
    )

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs) -> T:
            delay = cfg.base_delay
            for attempt in range(cfg.max_retries + 1):
                try:
                    return fn(*args, **kwargs)
                except cfg.exceptions:
                    if attempt >= cfg.max_retries:
                        raise
                    sleep_for = min(delay, cfg.max_delay)
                    if cfg.jitter:
                        sleep_for += random.uniform(0, cfg.jitter)
                    time.sleep(sleep_for)
                    delay *= cfg.backoff_factor

            raise RuntimeError("unreachable")

        return wrapper

    if func is not None:
        return decorator(func)
    return decorator
