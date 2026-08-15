def square_root(x, tolerance=1e-10, max_iterations=1000):
    if x < 0:
        raise ValueError("Cannot compute square root of a negative number")
    if x == 0:
        return 0.0

    guess = x if x >= 1 else 1.0
    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) < tolerance:
            return next_guess
        guess = next_guess
    return guess
