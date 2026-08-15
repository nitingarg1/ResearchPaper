import math


def square_root(x):
    """
    Compute the square root of a number.

    Reasoning about edge cases and failure modes:
    - Type errors: input may not be a number (str, None, list). Reject non-numeric.
    - bool is a subclass of int in Python; decide to accept (True/False -> 1.0/0.0)
      or reject. Here we reject bool to avoid silent surprises.
    - Negative numbers: real sqrt is undefined -> raise ValueError rather than
      returning a complex number (keeps return type consistent).
    - Zero: valid, returns 0.0.
    - NaN: sqrt(nan) is nan; propagate it (don't crash).
    - +inf: sqrt(inf) is inf; valid.
    - -inf: negative -> raise ValueError.
    - Very large finite values: math.sqrt handles them without overflow.
    - Floating point: result is approximate; that's inherent and acceptable.
    """
    if isinstance(x, bool):
        raise TypeError("Boolean is not a valid input for square_root.")

    if not isinstance(x, (int, float)):
        raise TypeError(f"Expected a real number, got {type(x).__name__}.")

    # NaN propagates rather than raising.
    if isinstance(x, float) and math.isnan(x):
        return float("nan")

    if x < 0:
        raise ValueError("Cannot compute the real square root of a negative number.")

    return math.sqrt(x)
