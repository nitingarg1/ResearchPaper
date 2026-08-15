import time
import threading

_sentinel = object()
_cache: dict = {}
_cache_lock = threading.Lock()


def retry(fn, max_attempts, base_delay=0, idempotency_key=None):
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    if idempotency_key is not None:
        with _cache_lock:
            cached = _cache.get(idempotency_key, _sentinel)
            if cached is not _sentinel:
                return cached

    for attempt in range(max_attempts):
        try:
            result = fn()
        except Exception as exc:
            if attempt < max_attempts - 1:
                delay = base_delay * (2 ** attempt)
                if delay:
                    time.sleep(delay)
            else:
                raise
        else:
            if idempotency_key is not None:
                with _cache_lock:
                    _cache[idempotency_key] = result
            return result
