# Specification
# -----------------------------------------------------------------------------
# Function: sqrt(x)
# Purpose : Compute the non-negative square root of a real number.
#
# Inputs:
#   x : int or float
#       The radicand whose square root is computed.
#
# Output:
#   float
#       The non-negative square root r such that r * r ~= x.
#
# Edge cases:
#   - x == 0            -> returns 0.0
#   - x == 1            -> returns 1.0
#   - 0 < x < 1         -> result is larger than x (e.g. sqrt(0.25) == 0.5)
#   - very large x      -> must not overflow or lose excessive precision
#   - perfect squares   -> result should be (numerically) exact
#   - bool input        -> rejected (bool is a subclass of int but not a
#                          meaningful radicand here)
#
# Failure modes:
#   - x is negative     -> raise ValueError (no real square root)
#   - x is not a number -> raise TypeError
#   - x is NaN          -> raise ValueError
#   - x is +infinity    -> raise ValueError (no finite result)
# -----------------------------------------------------------------------------

import math


def sqrt(x):
    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(x, bool):
        raise TypeError("x must be a real number, not bool")

    # Reject non-numeric types.
    if not isinstance(x, (int, float)):
        raise TypeError("x must be an int or float")

    x = float(x)

    # Reject NaN and infinity.
    if math.isnan(x):
        raise ValueError("x must not be NaN")
    if math.isinf(x):
        raise ValueError("x must be finite")

    # Reject negative numbers (no real square root).
    if x < 0.0:
        raise ValueError("x must be non-negative")

    # Trivial cases.
    if x == 0.0 or x == 1.0:
        return x

    # Newton-Raphson iteration: r_{n+1} = (r_n + x / r_n) / 2
    r = x
    while True:
        next_r = 0.5 * (r + x / r)
        if next_r == r or abs(next_r - r) <= 1e-15 * next_r:
            return next_r
        r = next_r
