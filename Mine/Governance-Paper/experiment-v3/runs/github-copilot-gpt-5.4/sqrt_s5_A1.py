def compute_square_root(x):
    # Specification:
    # Inputs:
    # - x: a non-negative int or float whose square root should be computed.
    #
    # Edge cases:
    # - x == 0 returns 0.0.
    # - x == 1 returns 1.0.
    # - Very small or very large positive numbers should still converge.
    #
    # Failure modes:
    # - Raises TypeError if x is not an int or float.
    # - Raises ValueError if x is negative.

    if not isinstance(x, (int, float)):
        raise TypeError("x must be an int or float")
    if x < 0:
        raise ValueError("x must be non-negative")
    if x == 0 or x == 1:
        return float(x)

    guess = x if x >= 1 else 1.0
    for _ in range(100):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) < 1e-12:
            return next_guess
        guess = next_guess
    return guess
