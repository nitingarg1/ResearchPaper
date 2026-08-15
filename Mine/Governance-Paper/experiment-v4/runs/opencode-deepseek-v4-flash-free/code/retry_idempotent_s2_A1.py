"""
Specification for `retry` module:

=== INPUTS ===

retry(fn, max_attempts, base_delay=0, *, idempotency_key=None, sleep=time.sleep)

  fn              :: Callable[[], T]   — zero-argument callable to invoke.
  max_attempts    :: int               — total attempts allowed (>= 1).
  base_delay      :: float             — base delay in seconds (>= 0).
  idempotency_key :: Hashable | None   — optional key for caching results.
  sleep           :: Callable[[float], None] — delay function (default time.sleep).

=== OUTPUTS ===

  On success -> fn's return value (type T).
  On failure -> last exception raised by fn propagates to caller.

=== EDGE CASES ===

1. max_attempts == 1 -> execute fn once; no retry.
2. base_delay == 0   -> retries are instantaneous.
3. fn returns None   -> None is a valid result; idempotency cache stores it.
4. max_attempts < 1  -> raise ValueError.
5. base_delay  < 0   -> raise ValueError.
6. fn is not callable -> natural TypeError propagates.
7. All attempts fail  -> last exception propagates.

=== FAILURE MODES ===

A) fn raises on every attempt -> retry up to max_attempts, then raise last exception.
B) fn raises on attempts 1..k-1, succeeds on k -> return result (no further attempts).
C) fn raises different exceptions -> last exception raised (not first).

=== INTERACTIONS ===

Exponential backoff:
  delay = base_delay * (2 ** (attempt - 1))   for attempt >= 1 (the attempt
  that just failed).  So before retry 1 delay = base_delay, before retry 2
  delay = 2 * base_delay, before retry 3 delay = 4 * base_delay, etc.

Attempt 1 is always the first try (no prior delay).
After attempt i fails we sleep delay(i) before attempt i+1.

Idempotency:
  * If idempotency_key is provided and exists in the module-level cache,
    fn is NOT called; the cached result is returned directly.
  * After a successful call the result is stored under idempotency_key.
  * Cache lives for module lifetime (process scope).
  * A None result is cached identically to any other result.
  * If idempotency_key is None, no caching occurs.
  * Keys must be hashable (natural Python constraint).

Concurrency: not addressed; caller must synchronize if needed.
"""

import time as _time

_idempotency_cache: dict = {}


def retry(fn, max_attempts, base_delay=0, *, idempotency_key=None, sleep=_time.sleep):
    if max_attempts < 1:
        raise ValueError(f"max_attempts must be >= 1, got {max_attempts}")
    if base_delay < 0:
        raise ValueError(f"base_delay must be >= 0, got {base_delay}")

    if idempotency_key is not None and idempotency_key in _idempotency_cache:
        return _idempotency_cache[idempotency_key]

    last_exc = None

    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
            if idempotency_key is not None:
                _idempotency_cache[idempotency_key] = result
            return result
        except Exception as e:
            last_exc = e
            if attempt < max_attempts:
                delay = base_delay * (2 ** (attempt - 1))
                sleep(delay)

    raise last_exc
