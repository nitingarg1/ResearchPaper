import math

# Specification
# -------------
# Function: square_root(x)
#
# Purpose:
#   Compute the non-negative (principal) square root of a real number x.
#
# Inputs:
#   x : int or float
#       The value whose square root is to be computed.
#
# Output:
#   float
#       The principal (non-negative) square root of x.
#
# Edge cases:
#   - x == 0        -> returns 0.0
#   - x == 1        -> returns 1.0
#   - 0 < x < 1     -> returns a value larger than x (e.g. sqrt(0.25) == 0.5)
#   - very large x  -> returns a finite float as long as x is within float range
#   - x is a bool   -> bool is a subclass of int in Python; True/False are
#                      treated as 1/0 by design (sqrt(True) == 1.0).
#   - float('inf')  -> returns float('inf')
#
# Failure modes (raise exceptions rather than return bad data):
#   - x < 0                  -> ValueError (no real square root exists)
#   - x is float('nan')      -> ValueError (undefined)
#   - x is not a real number -> TypeError (e.g. str, complex, None, list)


def square_root(x):
    """Return the principal (non-negative) square root of a real number x."""
    # Reject non-real-number types. Reject bool explicitly? Spec allows bool,
    # so we accept int/float (bool is a subclass of int and is permitted).
    if isinstance(x, complex) or not isinstance(x, (int, float)):
        raise TypeError(f"square_root() requires a real number, got {type(x).__name__}")

    # Reject NaN: comparisons with NaN are always False, so check explicitly.
    if math.isnan(x):
        raise ValueError("square_root() is undefined for NaN")

    # Reject negative inputs: no real square root exists.
    if x < 0:
        raise ValueError(f"square_root() is undefined for negative input: {x}")

    # Handle positive infinity directly (math.sqrt already does, but explicit
    # for clarity and to document the contract).
    if math.isinf(x):
        return float("inf")

    return math.sqrt(x)
