import functools
import random
import time
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")


def retry(
    *,
    attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    jitter: float = 0.1,
    exceptions: Iterable[type[BaseException]] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    if attempts < 1:
        raise ValueError("attempts must be >= 1")

    exc_types = tuple(exceptions)

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> T:
            wait = delay
            last_exc: BaseException | None = None

            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exc_types as exc:
                    last_exc = exc
                    if attempt == attempts:
                        break
                    sleep_for = wait + random.uniform(0, jitter) if jitter else wait
                    time.sleep(sleep_for)
                    wait *= backoff

            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator
