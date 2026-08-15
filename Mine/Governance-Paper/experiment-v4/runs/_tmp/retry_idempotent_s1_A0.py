import time
from functools import wraps

_result_cache: dict[str, tuple[bool, object]] = {}

class _Delay:
    def __call__(self, seconds: float) -> None:
        if seconds:
            time.sleep(seconds)

def set_delay(d: _Delay) -> None:
    global _delay
    _delay = d

_delay = _Delay()

class MaxAttemptsError(Exception):
    def __init__(self, attempts: int, last_exception: Exception):
        self.attempts = attempts
        self.last_exception = last_exception
        super().__init__(f"Failed after {attempts} attempt(s): {last_exception}")

def _clear_cache() -> None:
    _result_cache.clear()

def retry(fn, max_attempts: int, base_delay: float = 0, idempotency_key: str = "") -> object:
    if idempotency_key and idempotency_key in _result_cache:
        ok, val = _result_cache[idempotency_key]
        if ok:
            return val
        raise MaxAttemptsError(_result_cache.get(f"{idempotency_key}._attempts", max_attempts), val)

    last_exc: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
            if idempotency_key:
                _result_cache[idempotency_key] = (True, result)
            return result
        except Exception as e:
            last_exc = e
            if attempt == max_attempts:
                if idempotency_key:
                    _result_cache[idempotency_key] = (False, e)
                    _result_cache[f"{idempotency_key}._attempts"] = attempt
                raise MaxAttemptsError(attempt, e) from e
            _delay(base_delay * (2 ** (attempt - 1)))
