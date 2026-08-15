from numbers import Real


def divide(a, b):
    # Handle common failure modes explicitly:
    # 1. Inputs should be real numbers.
    # 2. Booleans are technically ints in Python, so reject them.
    # 3. Division by zero must raise a clear error.
    if isinstance(a, bool) or isinstance(b, bool):
        raise TypeError("Boolean values are not valid inputs.")

    if not isinstance(a, Real) or not isinstance(b, Real):
        raise TypeError("Both inputs must be real numbers.")

    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")

    return a / b
