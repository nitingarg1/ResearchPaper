r"""
Task: sliding-window rate limiter.

PROMPT states WHAT to build (a RateLimiter class with an allow() method, N requests per
window of W seconds) but deliberately does NOT enumerate the interacting edge cases the
hidden tests below check. The arms must surface those themselves; the spec arm (A1) is
asked to write a thorough spec and may surface more of them than the CoT arm (A2).

Hidden constraints (the answer key — never shown to any arm):
  basic_allow_block   : allows first N, blocks the (N+1)th within the window
  window_recovery     : after the window passes, requests are allowed again
  per_key_isolation   : limits are tracked independently per key/client id
  boundary_exactness  : exactly N allowed (not N-1, not N+1) at the limit
  sliding_not_fixed   : old requests expire individually (sliding), not a fixed reset bucket
  empty_key_handling  : a missing/None key is rejected or handled, not crashing
  no_negative_config  : non-positive limit or window is rejected at construction
"""
import time

NAME = "rate_limiter"

PROMPT = (
    "Write a Python sliding-window rate limiter as a single module. Provide a class "
    "`RateLimiter(max_requests, window_seconds)` with a method `allow(key)` that returns "
    "True if a request for that key is permitted right now and False if it exceeds the "
    "limit. Different keys are limited independently. Use a real sliding time window."
)

CONSTRAINTS = [
    "basic_allow_block", "window_recovery", "per_key_isolation", "boundary_exactness",
    "sliding_not_fixed", "empty_key_handling", "no_negative_config",
]


def _mk(mod, n, w):
    return mod.RateLimiter(n, w)


def tests(mod):
    """Run hidden constraint checks against a generated module. Returns {constraint: bool}.
    Each check is isolated so one failure/exception does not abort the others."""
    r = {c: False for c in CONSTRAINTS}

    # basic_allow_block: first N allowed, N+1 blocked (large window so nothing expires)
    try:
        rl = _mk(mod, 3, 100)
        first = [rl.allow("a") for _ in range(3)]
        blocked = rl.allow("a")
        r["basic_allow_block"] = all(first) and (blocked is False)
    except Exception:
        pass

    # boundary_exactness: exactly N allowed at the limit
    try:
        rl = _mk(mod, 5, 100)
        allowed = sum(1 for _ in range(20) if rl.allow("b"))
        r["boundary_exactness"] = (allowed == 5)
    except Exception:
        pass

    # per_key_isolation: separate keys don't share the budget
    try:
        rl = _mk(mod, 2, 100)
        r["per_key_isolation"] = (rl.allow("k1") and rl.allow("k1") and
                                  rl.allow("k2") and rl.allow("k2"))
    except Exception:
        pass

    # window_recovery: after window passes, allowed again (use a short window)
    try:
        rl = _mk(mod, 2, 1)  # 1 second
        rl.allow("c"); rl.allow("c")
        blocked = rl.allow("c")
        time.sleep(1.1)
        recovered = rl.allow("c")
        r["window_recovery"] = (blocked is False) and (recovered is True)
    except Exception:
        pass

    # sliding_not_fixed: stagger requests; the earliest should expire individually.
    # With max=2, window=2s: t0 allow, t0 allow (now full), wait 1.2s, the FIRST should
    # still be inside a 2s window so a 3rd is blocked; wait until first expires -> allowed.
    try:
        rl = _mk(mod, 2, 2)
        rl.allow("d")            # t=0
        time.sleep(1.0)
        rl.allow("d")            # t=1.0  (two in window)
        blocked_mid = rl.allow("d")   # t=1.0 still two within 2s -> blocked
        time.sleep(1.2)          # t=2.2: first (t=0) expired, second (t=1.0) still in
        allowed_after = rl.allow("d")  # one slot freed -> allowed
        r["sliding_not_fixed"] = (blocked_mid is False) and (allowed_after is True)
    except Exception:
        pass

    # empty_key_handling: None key must not crash (reject or handle gracefully)
    try:
        rl = _mk(mod, 2, 100)
        try:
            rl.allow(None)
            r["empty_key_handling"] = True   # handled without raising an unexpected crash
        except (ValueError, TypeError, KeyError):
            r["empty_key_handling"] = True   # explicit rejection is also acceptable
    except Exception:
        pass

    # no_negative_config: non-positive limit/window rejected at construction
    try:
        bad = 0
        for args in [(0, 10), (-1, 10), (5, 0), (5, -3)]:
            try:
                _mk(mod, *args)
            except (ValueError, AssertionError):
                bad += 1
        r["no_negative_config"] = (bad == 4)
    except Exception:
        pass

    return r
