def square_root(x: float) -> float:
    if x < 0:
        raise ValueError("square root is not defined for negative numbers")
    if x == 0:
        return 0.0

    guess = x
    for _ in range(20):
        guess = 0.5 * (guess + x / guess)
    return guess
