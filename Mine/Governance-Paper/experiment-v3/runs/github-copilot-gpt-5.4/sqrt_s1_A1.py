import math


# Specification:
# Inputs:
# - x: a non-negative finite real number (int or float, but not bool).
#
# Edge cases:
# - x == 0 returns 0.0.
# - x == 1 returns 1.0.
# - Very small and very large finite positive numbers are supported.
#
# Failure modes:
# - Raise TypeError if x is not an int or float, or if x is a bool.
# - Raise ValueError if x is negative, NaN, or infinite.
def square_root(x: float) -> float:
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("x must be a non-negative finite real number")
    if math.isnan(x) or math.isinf(x) or x < 0:
        raise ValueError("x must be a non-negative finite real number")
    if x == 0 or x == 1:
        return float(x)

    guess = x if x >= 1 else 1.0
    for _ in range(100):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= 1e-15 * max(1.0, next_guess):
            return next_guess
        guess = next_guess

    return guess
