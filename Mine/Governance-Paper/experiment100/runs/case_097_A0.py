import random
import time
from collections.abc import Callable, Iterable, TypeVar
from functools import wraps
from typing import ParamSpec

P = ParamSpec("P")
T = TypeVar("T")


class RetryError(Exception):
    def __init__(self, attempts: int, last_exc: BaseException) -> None:
        self.attempts = attempts
        self.last_exc = last_exc
        super().__init__(f"Failed after {attempts} attempts: {last_exc!r}")


def retry(
    *,
    attempts: int = 3,
    delay: float = 0.5,
    backoff: float = 2.0,
    max_delay: float = 30.0,
    jitter: float = 0.1,
    retry_on: Iterable[type[BaseException]] = (Exception,),
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    if delay < 0:
        raise ValueError("delay must be >= 0")
    if backoff < 1:
        raise ValueError("backoff must be >= 1")
    if max_delay < 0:
        raise ValueError("max_delay must be >= 0")
    if jitter < 0:
        raise ValueError("jitter must be >= 0")

    retryable = tuple(retry_on)

    def decorator(fn: Callable[P, T]) -> Callable[P, T]:
        @wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            wait = delay
            last_exc: BaseException | None = None

            for attempt in range(1, attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except retryable as exc:
                    last_exc = exc
                    if attempt == attempts:
                        break

                    sleep_for = min(wait, max_delay)
                    if jitter:
                        sleep_for *= 1 + random.uniform(-jitter, jitter)
                        sleep_for = max(0.0, sleep_for)

                    time.sleep(sleep_for)
                    wait = min(wait * backoff, max_delay)

            assert last_exc is not None
            raise RetryError(attempts, last_exc) from last_exc

        return wrapper

    return decorator
