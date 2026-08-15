import math
from numbers import Real


def square_root(x, tolerance=1e-12, max_iterations=1000):
    if isinstance(x, bool) or not isinstance(x, Real):
        raise TypeError("x must be a real number")
    if math.isnan(x):
        raise ValueError("x must not be NaN")
    if x < 0:
        raise ValueError("square root is not defined for negative real numbers")
    if math.isinf(x):
        return math.inf
    if x == 0:
        return 0.0

    guess = x if x >= 1 else 1.0

    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= tolerance * max(1.0, abs(next_guess)):
            return next_guess
        guess = next_guess

    raise RuntimeError("square root computation did not converge")
