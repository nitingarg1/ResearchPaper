import time
from functools import wraps

_delayer = time.sleep
_cache: dict[str, tuple[bool, object]] = {}


def retry(fn, max_attempts, base_delay=0, idempotency_key=None):
    if idempotency_key is not None and idempotency_key in _cache:
        _, result = _cache[idempotency_key]
        return result

    last_exc = None
    for attempt in range(max_attempts):
        try:
            result = fn()
            if idempotency_key is not None:
                _cache[idempotency_key] = (True, result)
            return result
        except Exception as e:
            last_exc = e
            if attempt < max_attempts - 1 and base_delay > 0:
                _delayer(base_delay * (2 ** attempt))

    raise last_exc


def set_delayer(delayer):
    global _delayer
    _delayer = delayer


def clear_cache():
    _cache.clear()
