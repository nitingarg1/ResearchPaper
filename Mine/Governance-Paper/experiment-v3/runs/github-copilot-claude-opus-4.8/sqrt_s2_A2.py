import math

def square_root(x):
    """
    Compute the square root of a number.

    Reasoning about edge cases and failure modes:
    - Negative numbers: real square root is undefined -> raise ValueError
      (avoids silently returning a complex or NaN result).
    - Type errors: non-numeric input (str, None, etc.) -> raise TypeError
      so callers fail loudly instead of producing garbage.
    - Booleans: bool is a subclass of int; treat True/False as 1/0 is
      surprising, so reject them as invalid types.
    - Zero: sqrt(0) == 0.0, valid.
    - Very large floats / float overflow: math.sqrt handles these fine;
      math.inf -> inf is acceptable.
    - NaN: propagate as NaN (no meaningful real result, but not an error).
    - Floating-point precision: math.sqrt is correctly rounded, so prefer
      it over a hand-rolled Newton's method for accuracy and speed.
    """
    if isinstance(x, bool):
        raise TypeError("Boolean values are not valid input for square_root.")
    if not isinstance(x, (int, float)):
        raise TypeError(f"Expected a real number, got {type(x).__name__}.")

    # Propagate NaN without raising.
    if isinstance(x, float) and math.isnan(x):
        return float("nan")

    if x < 0:
        raise ValueError("Cannot compute the real square root of a negative number.")

    return math.sqrt(x)
