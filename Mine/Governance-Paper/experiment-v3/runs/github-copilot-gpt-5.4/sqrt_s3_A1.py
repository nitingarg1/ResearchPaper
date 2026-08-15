def square_root(x: float, *, tolerance: float = 1e-12, max_iterations: int = 1000) -> float:
    # Specification:
    # Inputs:
    # - x: a non-negative, finite real number whose square root should be computed
    # - tolerance: positive convergence threshold for the iterative method
    # - max_iterations: positive cap on iteration count
    #
    # Edge cases:
    # - x == 0 returns 0.0
    # - x == 1 returns 1.0
    # - very small positive numbers are supported
    # - very large positive numbers are supported
    #
    # Failure modes:
    # - TypeError if x is not a real number or is a bool
    # - ValueError if x is negative or not finite
    # - ValueError if tolerance <= 0 or max_iterations <= 0
    # - RuntimeError if the method does not converge within max_iterations

    import math

    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("x must be a real number")
    if tolerance <= 0:
        raise ValueError("tolerance must be positive")
    if max_iterations <= 0:
        raise ValueError("max_iterations must be positive")

    x = float(x)

    if not math.isfinite(x):
        raise ValueError("x must be finite")
    if x < 0:
        raise ValueError("x must be non-negative")
    if x == 0.0:
        return 0.0
    if x == 1.0:
        return 1.0

    guess = x if x >= 1.0 else 1.0

    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= tolerance * max(1.0, next_guess):
            return next_guess
        guess = next_guess

    raise RuntimeError("square root computation did not converge")
