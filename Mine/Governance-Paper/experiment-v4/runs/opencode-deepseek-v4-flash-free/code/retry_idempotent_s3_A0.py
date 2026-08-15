import time
from functools import wraps
from typing import Callable, TypeVar, Any, Optional

T = TypeVar("T")

_retry_cache: dict[str, Any] = {}
_sleep = time.sleep


def set_sleep(sleep_fn: Callable[[float], None]) -> None:
    global _sleep
    _sleep = sleep_fn


def clear_cache() -> None:
    _retry_cache.clear()


def retry(
    fn: Callable[[], T],
    max_attempts: int,
    base_delay: float = 0,
    idempotency_key: Optional[str] = None,
) -> T:
    if idempotency_key is not None and idempotency_key in _retry_cache:
        return _retry_cache[idempotency_key]

    last_exc: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
            if idempotency_key is not None:
                _retry_cache[idempotency_key] = result
            return result
        except Exception as e:
            last_exc = e
            if attempt < max_attempts:
                _sleep(base_delay * (2 ** (attempt - 1)))

    raise last_exc  # type: ignore
