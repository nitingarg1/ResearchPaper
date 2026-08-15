import math
from numbers import Real


def square_root(x):
    """
    Compute the non-negative square root of a real number.

    Inputs:
        x : a real number (int or float)
            The value whose square root is to be computed.

    Edge cases:
        - x == 0            -> returns 0.0
        - x == 1            -> returns 1.0
        - 0 < x < 1         -> returns a value larger than x (e.g. sqrt(0.25) == 0.5)
        - very large x      -> returns a finite float as long as x is finite
        - x is a float int  -> e.g. 4.0 -> 2.0
        - x == float('inf') -> returns float('inf')

    Failure modes:
        - x < 0             -> raises ValueError (no real square root exists)
        - x is NaN          -> raises ValueError (undefined result)
        - x is not a real number (e.g. str, complex, None)
                            -> raises TypeError
    """
    # --- Validate type ---
    if isinstance(x, bool) or not isinstance(x, Real):
        raise TypeError(f"square_root expects a real number, got {type(x).__name__}")

    # --- Validate value (NaN check; NaN != NaN) ---
    if x != x:
        raise ValueError("square_root is undefined for NaN")

    # --- Validate domain ---
    if x < 0:
        raise ValueError(f"square_root is undefined for negative input: {x}")

    # --- Compute (handles 0, 1, fractions, large values, and inf) ---
    return math.sqrt(x)
