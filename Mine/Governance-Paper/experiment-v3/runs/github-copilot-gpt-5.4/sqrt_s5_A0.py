def square_root(x):
    if x < 0:
        raise ValueError("square root is not defined for negative numbers")
    return x ** 0.5
