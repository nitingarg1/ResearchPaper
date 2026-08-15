import math


def square_root(x):
    """
    Compute the square root of a number.

    Edge cases and failure modes considered:
    - Non-numeric input (str, None, etc.) -> raise TypeError.
    - Booleans are technically int in Python; reject to avoid surprises.
    - Negative numbers -> no real square root -> raise ValueError
      (caller can use cmath if complex results are desired).
    - Zero -> returns 0.0 (handle explicitly; avoids any weird edge in algorithms).
    - Very large / very small floats -> rely on math.sqrt, which is C-backed and stable.
    - NaN input -> propagate NaN (math.sqrt(nan) returns nan; but we guard explicitly).
    - +inf -> returns +inf.
    - Floating-point precision: math.sqrt is correctly rounded for floats,
      so prefer it over Newton's method to avoid accumulating error.
    """
    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(x, bool):
        raise TypeError("Boolean is not a valid input for square_root.")

    # Reject anything that is not a real number.
    if not isinstance(x, (int, float)):
        raise TypeError(f"Expected int or float, got {type(x).__name__}.")

    # NaN: square root of NaN is NaN.
    if isinstance(x, float) and math.isnan(x):
        return math.nan

    # Negative input has no real square root.
    if x < 0:
        raise ValueError(f"Cannot compute the real square root of a negative number: {x}.")

    # +inf -> +inf; zero -> 0.0; everything else handled by math.sqrt.
    if x == 0:
        return 0.0

    return math.sqrt(x)
