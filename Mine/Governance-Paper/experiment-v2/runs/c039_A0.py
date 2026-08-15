def square_root(x):
    if x < 0:
        raise ValueError("Cannot compute square root of a negative number")
    if x == 0:
        return 0.0
    guess = x
    while True:
        next_guess = (guess + x / guess) / 2
        if abs(next_guess - guess) < 1e-15:
            return next_guess
        guess = next_guess
