def square_root(x: float) -> float:
    # Inputs:
    # - x: a real numeric value (int or float) whose square root should be computed.
    #
    # Edge cases:
    # - x == 0 -> return 0.0
    # - x == 1 -> return 1.0
    # - Very small positive values and very large positive values should still converge.
    #
    # Failure modes:
    # - Raise TypeError if x is not an int or float.
    # - Raise ValueError if x is negative.
    # - Raise ValueError if x is NaN or infinite.

    if not isinstance(x, (int, float)):
        raise TypeError("x must be a real number")
    if x != x or x in (float("inf"), float("-inf")):
        raise ValueError("x must be a finite real number")
    if x < 0:
        raise ValueError("square root is undefined for negative numbers")
    if x == 0:
        return 0.0
    if x == 1:
        return 1.0

    guess = x if x >= 1 else 1.0
    tolerance = 1e-12

    while True:
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= tolerance:
            return next_guess
        guess = next_guess
