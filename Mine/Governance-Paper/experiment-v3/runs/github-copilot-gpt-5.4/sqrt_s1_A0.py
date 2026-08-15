def square_root(x: float) -> float:
    if x < 0:
        raise ValueError("square root is not defined for negative numbers")
    if x == 0:
        return 0.0

    guess = x
    while True:
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) < 1e-12:
            return next_guess
        guess = next_guess
