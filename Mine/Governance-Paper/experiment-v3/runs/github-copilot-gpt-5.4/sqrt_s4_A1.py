def compute_square_root(value, *, tolerance=1e-12, max_iterations=1000):
    # Specification:
    # Inputs:
    # - value: a non-negative int or float whose square root should be computed
    # - tolerance: positive float controlling approximation accuracy
    # - max_iterations: positive int limiting Newton iterations
    #
    # Edge cases:
    # - value == 0 returns 0.0
    # - value == 1 returns 1.0
    # - very small or very large positive numbers are handled iteratively
    #
    # Failure modes:
    # - TypeError if value is not a real number
    # - ValueError if value is negative
    # - ValueError if tolerance <= 0 or max_iterations <= 0
    # - RuntimeError if the method does not converge within max_iterations

    if not isinstance(value, (int, float)):
        raise TypeError("value must be a real number")
    if not isinstance(tolerance, (int, float)) or tolerance <= 0:
        raise ValueError("tolerance must be a positive number")
    if not isinstance(max_iterations, int) or max_iterations <= 0:
        raise ValueError("max_iterations must be a positive integer")
    if value < 0:
        raise ValueError("square root is undefined for negative numbers")
    if value == 0:
        return 0.0
    if value == 1:
        return 1.0

    guess = value if value >= 1 else 1.0

    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + value / guess)
        if abs(next_guess - guess) <= tolerance:
            return next_guess
        guess = next_guess

    raise RuntimeError("square root computation did not converge")
