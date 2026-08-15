"""
retry — configurable retry with exponential backoff and optional idempotency.

SPECIFICATION
=============

FUNCTION: retry

INPUTS:
    fn              — Callable[[…], Any]            The function to call and retry.
    max_attempts    — int (>0)                      Maximum number of times to
                                                    invoke fn (first call + retries).
    base_delay      — float (>=0)                   Base delay in seconds. The nth
                                                    retry (0-indexed) waits
                                                    base_delay * (2**n).
    idempotency_key — Any (hashable), optional      Cache key.  When provided, a
                                                    successful call stores its result
                                                    so future calls with the same key
                                                    return the cached value without
                                                    invoking fn again.
    sleep           — Callable[[float], Any], optional
                                                    Sleep function used between
                                                    retries.  Defaults to time.sleep.
                                                    Exposed so callers can inject a
                                                    mock during testing.

OUTPUTS:
    The return value of fn (or the cached value for a known idempotency_key).

BEHAVIOR:
    1. If idempotency_key is provided and found in the module-level cache,
       return the cached value immediately — fn is NOT called.
    2. Loop up to max_attempts times, each time calling fn().
    3. If fn returns normally:
       a. Cache the result under idempotency_key (if provided).
       b. Return the result.
    4. If fn raises:
       a. If fewer than max_attempts calls have been made total, sleep for
          the calculated delay and retry.
       b. If max_attempts calls have been exhausted, re-raise the last
          exception.
    5. Delay formula: delay = base_delay * (2 ** retry_index)
       where retry_index starts at 0 for the first *re*try (i.e. the second
       call overall).

EDGE CASES / FAILURE MODES:
    - max_attempts <= 0  →  raise ValueError("max_attempts must be >= 1")
    - base_delay < 0     →  raise ValueError("base_delay must be >= 0")
    - fn not callable    →  raise TypeError on the first attempt to call it.
    - max_attempts == 1  →  fn is called exactly once; no retry on failure.
    - base_delay == 0    →  no wall-clock delay between retries (sleep(0) is
                            effectively a no-op).
    - Falsy return values (None, False, 0, "", []) are treated as *success* —
      only exceptions signal failure.
    - SystemExit / KeyboardInterrupt / GeneratorExit propagate immediately
      without retry (they are not transient failures).
    - Concurrent calls with the same idempotency_key: there is a TOCTOU race.
      Both may run fn, and the last to complete wins in the cache.  This is
      a deliberate simplification — no distributed lock.
    - Unhashable idempotency_key: let the natural TypeError propagate.
    - Cache growth: the module-level dict is unbounded.  Long-running
      processes with many unique keys should manage eviction externally.
    - The cache holds a reference to fn's return value; callers that mutate
      their result after the fact will see the mutation reflected in the
      cache.

INTERACTIONS:
    - idempotency_key + retries: if fn fails on the first call, nothing is
      cached, so retries proceed normally.
    - idempotency_key + success: once fn succeeds the result is cached;
      subsequent calls skip fn entirely (no retries needed).
    - If fn is a closure / partial / bound method, each retry is a fresh
      call with the original arguments.
"""

import time

# ---------------------------------------------------------------------------
# Module-level cache for idempotent calls.
# Maps idempotency_key → last successfully returned value.
# ---------------------------------------------------------------------------
_CACHE: dict = {}


def retry(
    fn,
    max_attempts: int,
    base_delay: float = 0,
    *,
    idempotency_key=None,
    sleep=time.sleep,
):
    """Call *fn*, retrying on failure with exponential backoff.

    See the module docstring for the full specification.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    if base_delay < 0:
        raise ValueError("base_delay must be >= 0")

    # --- idempotency: short-circuit when a result is already known ----------
    if idempotency_key is not None and idempotency_key in _CACHE:
        return _CACHE[idempotency_key]

    # --- main retry loop ----------------------------------------------------
    last_exc = None

    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
        except BaseException as exc:
            # Propagate "shouldn't-retry" exceptions immediately.
            if isinstance(exc, (SystemExit, KeyboardInterrupt, GeneratorExit)):
                raise
            last_exc = exc
            if attempt < max_attempts:
                retry_index = attempt - 1  # 0‑based index for the *next* call
                delay = base_delay * (2 ** retry_index)
                sleep(delay)
            continue

        # --- success --------------------------------------------------------
        if idempotency_key is not None:
            _CACHE[idempotency_key] = result
        return result

    # --- all attempts exhausted ---------------------------------------------
    raise last_exc  # type: ignore[misc]  — guaranteed non‑None if we get here
