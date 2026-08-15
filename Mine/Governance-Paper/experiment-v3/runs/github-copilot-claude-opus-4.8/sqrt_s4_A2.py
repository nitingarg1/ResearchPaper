import math

def square_root(x):
    """
    Compute the square root of a number.

    Edge cases / failure modes considered:
    - Negative numbers: real sqrt undefined -> raise ValueError (avoid silent NaN).
    - Non-numeric input (str, None, etc.): reject with TypeError.
    - Booleans: technically int subclass; treat as invalid to avoid surprises.
    - NaN input: propagate as NaN (can't meaningfully sqrt it) -> return NaN.
    - Infinity: math.sqrt(inf) == inf, which is correct.
    - Zero (including -0.0): sqrt is 0.0.
    - Very large floats: rely on math.sqrt, which handles range fine.
    - Precision: use math.sqrt for hardware-accurate, well-tested result.
    """
    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(x, bool):
        raise TypeError("square_root() does not accept booleans")

    if not isinstance(x, (int, float)):
        raise TypeError(f"square_root() requires an int or float, got {type(x).__name__}")

    # Convert to float for uniform handling.
    x = float(x)

    # Propagate NaN rather than raising.
    if math.isnan(x):
        return float("nan")

    if x < 0:
        raise ValueError(f"square_root() is undefined for negative input: {x}")

    return math.sqrt(x)
