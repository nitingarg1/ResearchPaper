def square_root(x):
    if x < 0:
        raise ValueError("Cannot compute square root of a negative number")
    if x == 0:
        return 0.0

    guess = x
    while True:
        next_guess = 0.5 * (guess + x / guess)
        if abs(next_guess - guess) < 1e-10:
            return next_guess
        guess = next_guess
