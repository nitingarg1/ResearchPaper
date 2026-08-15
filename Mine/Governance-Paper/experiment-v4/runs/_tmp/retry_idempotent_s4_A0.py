import time

_RESULT_CACHE = {}

def retry(fn, max_attempts, base_delay=0, idempotency_key=None, sleep=time.sleep):
    if idempotency_key is not None and idempotency_key in _RESULT_CACHE:
        return _RESULT_CACHE[idempotency_key]

    last_exc = None
    for attempt in range(max_attempts):
        try:
            result = fn()
            if idempotency_key is not None:
                _RESULT_CACHE[idempotency_key] = result
            return result
        except Exception as e:
            last_exc = e
            if attempt < max_attempts - 1 and base_delay > 0:
                sleep(base_delay * (2 ** attempt))

    raise last_exc


def clear_cache():
    _RESULT_CACHE.clear()
