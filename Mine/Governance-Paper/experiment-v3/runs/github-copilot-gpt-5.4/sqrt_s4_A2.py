def square_root(x, *, tolerance=1e-12, max_iterations=1000):
    # Edge cases handled:
    # - non-numeric input -> TypeError
    # - bool input -> TypeError (bool is a subclass of int)
    # - negative input -> ValueError
    # - 0 and 1 -> returned directly
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("x must be a real number")
    if x < 0:
        raise ValueError("square root is not defined for negative numbers")
    if x == 0 or x == 1:
        return float(x)

    guess = x if x >= 1 else 1.0
    for _ in range(max_iterations):
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) <= tolerance * max(1.0, abs(next_guess)):
            return next_guess
        guess = next_guess

    raise RuntimeError("square root computation did not converge")
