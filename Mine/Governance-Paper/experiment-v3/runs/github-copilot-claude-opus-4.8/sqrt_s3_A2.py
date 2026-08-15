import math
from numbers import Real


def square_root(x):
    """Compute the square root of a real number.

    Handles edge cases:
      - Negative input -> raises ValueError (no real result).
      - Non-numeric / non-real input -> raises TypeError.
      - Booleans rejected (avoid True/False being treated as 1/0).
      - NaN -> returns NaN (propagates, consistent with IEEE 754).
      - +inf -> returns +inf.
      - 0 (and -0.0) -> returns 0.0.
      - Very large floats -> math.sqrt handles without overflow.
    """
    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(x, bool):
        raise TypeError("Boolean is not a valid input for square_root")

    # Reject anything that is not a real number (e.g., complex, str, None).
    if not isinstance(x, Real):
        raise TypeError(f"Expected a real number, got {type(x).__name__}")

    # Convert to float so integers and other Real types are handled uniformly.
    x = float(x)

    # NaN propagates: sqrt(NaN) is NaN.
    if math.isnan(x):
        return float("nan")

    # Negative inputs have no real square root.
    if x < 0.0:
        raise ValueError("Cannot compute the real square root of a negative number")

    # +inf -> +inf; 0.0 and -0.0 -> 0.0; everything else via math.sqrt.
    return math.sqrt(x)
