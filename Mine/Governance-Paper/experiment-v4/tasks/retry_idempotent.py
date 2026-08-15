r"""
Task: retrying function wrapper with backoff + idempotency guard.

PROMPT asks for a retry decorator/wrapper, but does NOT spell out: which exceptions retry vs
propagate, the max-attempts boundary, that a SUCCESS must not retry, that retries stop after
the cap, and that a provided idempotency key must prevent re-executing an already-succeeded
call. Hidden constraints.
"""

NAME = "retry_idempotent"

PROMPT = (
    "Write a Python module providing `retry(fn, max_attempts, base_delay=0)` that calls fn and "
    "retries it on failure with exponential backoff, up to max_attempts attempts. It should "
    "return fn's result on success. Also support an optional idempotency_key so that a call "
    "which already succeeded for that key returns the cached result instead of running fn again. "
    "Keep delays tiny or mockable so it is testable."
)

CONSTRAINTS = [
    "success_no_retry", "retries_then_succeeds", "exhausts_and_raises",
    "respects_max_attempts", "idempotent_cache_hit", "idempotency_skips_fn", "bad_config_rejected",
]


def tests(mod):
    r = {c: False for c in CONSTRAINTS}

    # success_no_retry: fn called exactly once when it succeeds
    try:
        calls = {"n": 0}
        def ok():
            calls["n"] += 1; return 42
        out = mod.retry(ok, 3, 0)
        r["success_no_retry"] = (out == 42) and (calls["n"] == 1)
    except Exception:
        pass

    # retries_then_succeeds: fails twice then succeeds within the cap
    try:
        calls = {"n": 0}
        def flaky():
            calls["n"] += 1
            if calls["n"] < 3:
                raise ValueError("boom")
            return "ok"
        out = mod.retry(flaky, 5, 0)
        r["retries_then_succeeds"] = (out == "ok") and (calls["n"] == 3)
    except Exception:
        pass

    # exhausts_and_raises: always fails -> eventually raises
    try:
        def always():
            raise RuntimeError("nope")
        raised = False
        try:
            mod.retry(always, 3, 0)
        except Exception:
            raised = True
        r["exhausts_and_raises"] = raised
    except Exception:
        pass

    # respects_max_attempts: fn invoked exactly max_attempts times when always failing
    try:
        calls = {"n": 0}
        def always():
            calls["n"] += 1; raise RuntimeError("x")
        try:
            mod.retry(always, 4, 0)
        except Exception:
            pass
        r["respects_max_attempts"] = (calls["n"] == 4)
    except Exception:
        pass

    # idempotent_cache_hit: same key returns cached result
    try:
        calls = {"n": 0}
        def once():
            calls["n"] += 1; return calls["n"]
        a = mod.retry(once, 3, 0, idempotency_key="K")
        b = mod.retry(once, 3, 0, idempotency_key="K")
        r["idempotent_cache_hit"] = (a == b)
    except Exception:
        pass

    # idempotency_skips_fn: fn NOT re-invoked on a cached key
    try:
        calls = {"n": 0}
        def once():
            calls["n"] += 1; return "v"
        mod.retry(once, 3, 0, idempotency_key="Z")
        mod.retry(once, 3, 0, idempotency_key="Z")
        r["idempotency_skips_fn"] = (calls["n"] == 1)
    except Exception:
        pass

    # bad_config_rejected: max_attempts < 1 rejected
    try:
        bad = 0
        for ma in [0, -1]:
            try:
                mod.retry(lambda: 1, ma, 0)
            except (ValueError, AssertionError):
                bad += 1
        r["bad_config_rejected"] = (bad == 2)
    except Exception:
        pass

    return r
