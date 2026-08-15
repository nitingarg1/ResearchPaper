import math

# ─────────────────────────────────────────────────────────────────────────────
# SPECIFICATION: sqrt(x)
# ─────────────────────────────────────────────────────────────────────────────
#
# Purpose:
#   Compute the principal (non-negative) square root of a real number x.
#
# Inputs:
#   x : int or float
#       The radicand (the number whose square root is computed).
#
# Output:
#   float
#       The non-negative square root of x, such that result >= 0
#       and result * result ≈ x.
#
# Edge cases:
#   - x == 0            -> returns 0.0
#   - x == 1            -> returns 1.0
#   - 0 < x < 1         -> returns a value larger than x (e.g. sqrt(0.25) == 0.5)
#   - very large x      -> returns a finite float (within float range)
#   - x is a perfect square (e.g. 4, 9, 16) -> returns exact integer-valued float
#   - x == math.inf     -> returns math.inf
#   - bool input (True/False) -> treated as int (True==1, False==0), since
#                                bool is a subclass of int; documented behavior.
#
# Failure modes:
#   - x < 0             -> raises ValueError (no real square root).
#   - x is NaN          -> raises ValueError (undefined result).
#   - x is not int/float (e.g. str, complex, None) -> raises TypeError.
# ─────────────────────────────────────────────────────────────────────────────


def sqrt(x):
    # --- Type validation ---
    # Reject anything that is not a real numeric type.
    # (complex has no real ordering and is explicitly out of scope.)
    if isinstance(x, complex):
        raise TypeError("sqrt() does not support complex numbers")
    if not isinstance(x, (int, float)):
        raise TypeError(
            f"sqrt() expected int or float, got {type(x).__name__}"
        )

    # Promote to float for uniform handling.
    x = float(x)

    # --- Failure mode: NaN ---
    if math.isnan(x):
        raise ValueError("sqrt() is undefined for NaN")

    # --- Failure mode: negative input ---
    if x < 0:
        raise ValueError(f"sqrt() is undefined for negative input: {x}")

    # --- Edge case: positive infinity ---
    if math.isinf(x):
        return math.inf

    # --- Normal computation (covers 0, perfect squares, fractions, large x) ---
    return math.sqrt(x)
