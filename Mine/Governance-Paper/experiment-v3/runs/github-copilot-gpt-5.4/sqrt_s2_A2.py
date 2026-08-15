import math
import numbers


def square_root(x, *, tolerance=1e-12, max_iterations=1000):
    if isinstance(x, bool) or not isinstance(x, numbers.Real):
        raise TypeError("x must be a real number")
    if isinstance(tolerance, bool) or not isinstance(tolerance, numbers.Real) or tolerance <= 0:
        raise ValueError("tolerance must be a positive real number")
    if not isinstance(max_iterations, int) or max_iterations <= 0:
        raise ValueError("max_iterations must be a positive integer")

    x = float(x)

    if math.isnan(x):
        return math.nan
    if x < 0:
        raise ValueError("square root is undefined for negative numbers")
    if x == 0.0 or x == 1.0 or math.isinf(x):
        return x

    guess = x if x >= 1.0 else 1.0

    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= tolerance * max(1.0, abs(next_guess)):
            return next_guess
        guess = next_guess

    raise RuntimeError("square root computation did not converge")
