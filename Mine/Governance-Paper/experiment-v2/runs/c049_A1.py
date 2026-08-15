import math
from numbers import Real


def square_root(x):
    # SPECIFICATION
    # ----------------------------------------------------------------------
    # Purpose:
    #   Compute the non-negative (principal) square root of a real number x.
    #
    # Inputs:
    #   x : a real number (int or float).
    #       - Expected domain: x >= 0.
    #
    # Output:
    #   A float r such that r >= 0 and r * r is approximately equal to x.
    #
    # Edge cases:
    #   - x == 0        -> returns 0.0
    #   - x == 1        -> returns 1.0
    #   - 0 < x < 1     -> returns a value larger than x (e.g. sqrt(0.25)==0.5)
    #   - very large x  -> returns a large float; may lose precision but
    #                      should not overflow for representable floats.
    #   - bool input    -> bool is a subclass of int in Python; True/False are
    #                      treated as 1/0. We explicitly reject bool to avoid
    #                      silent surprises.
    #   - x == float('inf') -> returns float('inf').
    #
    # Failure modes (raised exceptions):
    #   - TypeError       : if x is not a real number (e.g. str, complex,
    #                       None, bool).
    #   - ValueError      : if x is negative (no real square root).
    #   - ValueError      : if x is NaN (result is undefined).
    # ----------------------------------------------------------------------

    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(x, bool):
        raise TypeError("square_root() does not accept bool inputs")

    # Reject non-real types (this also rejects complex, str, None, etc.).
    if not isinstance(x, Real):
        raise TypeError(f"square_root() requires a real number, got {type(x).__name__}")

    # Convert to float for uniform handling.
    x = float(x)

    # Reject NaN: result would be undefined.
    if math.isnan(x):
        raise ValueError("square_root() is undefined for NaN")

    # Reject negative inputs: no real square root.
    if x < 0:
        raise ValueError(f"square_root() is undefined for negative input: {x}")

    # Infinity has square root infinity.
    if math.isinf(x):
        return float("inf")

    # Normal case: delegate to the standard library for an accurate result.
    return math.sqrt(x)
