import time


IDEMPOTENCY_CACHE: dict = {}


def retry(fn, max_attempts, base_delay=0, idempotency_key=None):
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    if idempotency_key is not None and idempotency_key in IDEMPOTENCY_CACHE:
        return IDEMPOTENCY_CACHE[idempotency_key]

    last_exception = None
    for attempt in range(max_attempts):
        try:
            result = fn()
            if idempotency_key is not None:
                IDEMPOTENCY_CACHE[idempotency_key] = result
            return result
        except Exception as e:
            last_exception = e
            if attempt < max_attempts - 1:
                delay = base_delay * (2**attempt)
                if delay > 0:
                    time.sleep(delay)

    raise last_exception
