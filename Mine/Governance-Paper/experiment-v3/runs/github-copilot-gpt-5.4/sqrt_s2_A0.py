def square_root(x, tolerance=1e-10):
    if x < 0:
        raise ValueError("square root is not defined for negative numbers")
    if x == 0:
        return 0.0

    guess = x
    while abs(guess * guess - x) > tolerance:
        guess = 0.5 * (guess + x / guess)
    return guess
