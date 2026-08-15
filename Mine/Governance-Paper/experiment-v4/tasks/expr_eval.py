r"""
Task: arithmetic expression evaluator with operator precedence.

PROMPT asks for an evaluator of arithmetic strings, but does NOT enumerate: precedence
(* / before + -), parentheses, unary minus, division-by-zero handling, and rejection of
malformed input. Those interacting rules are the hidden constraints — a classic case where a
written spec pins behavior that an ad-hoc pass gets partially right.
"""

NAME = "expr_eval"

PROMPT = (
    "Write a Python module with a function `evaluate(expr)` that evaluates an arithmetic "
    "expression given as a string and returns the numeric result. Support +, -, *, / and "
    "parentheses over integers and decimals. Do not use eval()."
)

CONSTRAINTS = [
    "basic_add", "precedence", "parentheses", "unary_minus",
    "div_by_zero", "reject_malformed", "decimal_support",
]


def _approx(a, b, eps=1e-6):
    try:
        return abs(float(a) - float(b)) < eps
    except Exception:
        return False


def tests(mod):
    r = {c: False for c in CONSTRAINTS}

    try:
        r["basic_add"] = _approx(mod.evaluate("1 + 2"), 3)
    except Exception:
        pass

    try:
        r["precedence"] = _approx(mod.evaluate("2 + 3 * 4"), 14)
    except Exception:
        pass

    try:
        r["parentheses"] = _approx(mod.evaluate("(2 + 3) * 4"), 20)
    except Exception:
        pass

    try:
        r["unary_minus"] = _approx(mod.evaluate("-3 + 5"), 2)
    except Exception:
        pass

    # div_by_zero: must raise (not return inf / crash with bare ZeroDivisionError is fine as raise)
    try:
        raised = False
        try:
            mod.evaluate("1 / 0")
        except Exception:
            raised = True
        r["div_by_zero"] = raised
    except Exception:
        pass

    # reject_malformed: garbage must raise, not silently return
    try:
        raised = False
        try:
            mod.evaluate("2 + * 3")
        except Exception:
            raised = True
        r["reject_malformed"] = raised
    except Exception:
        pass

    try:
        r["decimal_support"] = _approx(mod.evaluate("1.5 * 2"), 3.0)
    except Exception:
        pass

    return r
