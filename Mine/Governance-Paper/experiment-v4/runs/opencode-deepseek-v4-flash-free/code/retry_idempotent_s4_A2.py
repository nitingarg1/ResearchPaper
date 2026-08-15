import time

_retry_cache: dict = {}

def retry(fn, max_attempts, base_delay=0, idempotency_key=None, sleep=time.sleep):
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    if idempotency_key is not None and idempotency_key in _retry_cache:
        return _retry_cache[idempotency_key]

    last_exception = None

    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
            if idempotency_key is not None:
                _retry_cache[idempotency_key] = result
            return result
        except Exception as e:
            last_exception = e
            if attempt < max_attempts:
                delay = base_delay * (2 ** (attempt - 1))
                if delay > 0:
                    sleep(delay)

    raise last_exception  # type: ignore[misc]
