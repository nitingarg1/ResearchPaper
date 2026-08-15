import time

__all__ = ["Retrier", "retry", "clear_cache"]


class Retrier:
    def __init__(self, sleep=time.sleep):
        self._sleep = sleep
        self._cache = {}

    def retry(self, fn, max_attempts, base_delay=0, *, idempotency_key=None):
        if max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")

        if idempotency_key is not None and idempotency_key in self._cache:
            return self._cache[idempotency_key]

        last_exception = None

        for attempt in range(max_attempts):
            try:
                result = fn()
                if idempotency_key is not None:
                    self._cache[idempotency_key] = result
                return result
            except Exception as exc:
                last_exception = exc
                if attempt < max_attempts - 1:
                    delay = base_delay * (2 ** attempt)
                    if delay > 0:
                        self._sleep(delay)

        raise last_exception

    def clear_cache(self):
        self._cache.clear()


_default_retrier = Retrier()


def retry(fn, max_attempts, base_delay=0, *, idempotency_key=None):
    return _default_retrier.retry(fn, max_attempts, base_delay, idempotency_key=idempotency_key)


def clear_cache():
    _default_retrier.clear_cache()
