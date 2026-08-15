import math
from numbers import Real


def square_root(x: Real, *, tolerance: float = 1e-12, max_iterations: int = 1000) -> float:
    # Edge cases handled first: reject non-real inputs, booleans, negatives, and invalid tuning params.
    if isinstance(x, bool) or not isinstance(x, Real):
        raise TypeError("x must be a real number")
    if tolerance <= 0:
        raise ValueError("tolerance must be positive")
    if max_iterations <= 0:
        raise ValueError("max_iterations must be positive")

    x = float(x)

    if math.isnan(x):
        return math.nan
    if math.isinf(x):
        if x > 0:
            return math.inf
        raise ValueError("square root is undefined for negative infinity")
    if x < 0:
        raise ValueError("square root is undefined for negative numbers")
    if x == 0.0:
        return 0.0

    guess = x if x >= 1.0 else 1.0

    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= tolerance * max(1.0, abs(next_guess)):
            return next_guess
        guess = next_guess

    raise RuntimeError("square root did not converge")
