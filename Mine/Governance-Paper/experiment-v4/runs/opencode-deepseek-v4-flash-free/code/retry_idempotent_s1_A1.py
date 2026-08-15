"""
retry module — exponential backoff retry with optional idempotency caching.

Specification:
===============

Function: retry(fn, max_attempts, base_delay=0, *, idempotency_key=None, sleep=None)

Inputs:
  fn              — zero-argument callable to invoke and possibly retry.
  max_attempts    — positive int, max number of times to call fn (including first attempt).
  base_delay      — non-negative float/int, base delay in seconds for exponential backoff.
                    delay for attempt N (1-indexed) = base_delay * 2 ** (attempt - 1).
  idempotency_key — optional hashable value. If provided and a previous call with the same
                    key succeeded, return the cached result without calling fn.
  sleep           — callable(delay_seconds) that blocks. Defaults to time.sleep.
                    Provided for testability / mocking.

Outputs:
  Returns the return value of fn on its first successful invocation.
  If all max_attempts attempts fail, raises the last exception raised by fn.

Edge Cases:
  1. max_attempts <= 0  →  raise ValueError("max_attempts must be >= 1")
  2. base_delay < 0     →  raise ValueError("base_delay must be non-negative")
  3. fn is not callable →  raise TypeError immediately (not caught by retry)
  4. max_attempts = 1   →  exactly one call, no retry.
  5. base_delay = 0     →  zero delay between retries (exponential still yields 0).
  6. fn succeeds on try N (< max_attempts)  →  return result, no further attempts.
  7. fn raises on all max_attempts          →  let the last exception propagate.
  8. fn raises different exceptions across attempts → last exception propagates.

Idempotency Key behavior:
   9. First call with key K and fn succeeds  →  result cached under K, returned.
  10. Subsequent call with same key K        →  cached result returned, fn NOT called.
  11. If fn fails (any attempt) with key K   →  nothing cached, normal retry logic applies.
  12. Calls without idempotency_key          →  no caching, unaffected.
  13. Key is not hashable                    →  TypeError from dict (by design — caller error).
  14. Cache is module-level dict; persists for process lifetime.
      Thread-safety: NOT guaranteed (out of scope for this module).

Failure modes:
  - fn timeout / hang:      outside scope — caller must handle via async or signal.
  - KeyboardInterrupt:      NOT caught — propagates immediately.
  - BaseException subclasses (SystemExit, GeneratorExit): NOT caught (only Exception).
  - fn returning None:      valid result, cached and returned as-is.
  - Cache key collision:    caller's responsibility to choose unique keys.

Interactions:
  - idempotency_key + max_attempts: if key is cached, max_attempts is irrelevant.
  - idempotency_key + base_delay:   if key is cached, no delay, no fn call.
  - sleep mocking:                  tests can pass a recording/mock sleep to verify delays.
"""

import time

_retry_cache: dict = {}


def retry(
    fn,
    max_attempts,
    base_delay=0,
    *,
    idempotency_key=None,
    sleep=None,
):
    if not callable(fn):
        raise TypeError("fn must be callable")
    if not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError("max_attempts must be an int >= 1")
    if not isinstance(base_delay, (int, float)) or base_delay < 0:
        raise ValueError("base_delay must be a non-negative number")

    if sleep is None:
        sleep = time.sleep

    if idempotency_key is not None and idempotency_key in _retry_cache:
        return _retry_cache[idempotency_key]

    last_exception = None

    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
        except Exception as exc:
            last_exception = exc
            if attempt < max_attempts:
                delay = base_delay * (2 ** (attempt - 1))
                if delay > 0:
                    sleep(delay)
            continue
        else:
            if idempotency_key is not None:
                _retry_cache[idempotency_key] = result
            return result

    raise last_exception
