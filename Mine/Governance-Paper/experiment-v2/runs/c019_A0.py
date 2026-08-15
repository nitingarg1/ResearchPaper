def sqrt(x):
    if x < 0:
        raise ValueError("Cannot compute square root of a negative number")
    if x == 0:
        return 0.0
    guess = x
    while True:
        new_guess = (guess + x / guess) / 2
        if abs(new_guess - guess) < 1e-10:
            return new_guess
        guess = new_guess
