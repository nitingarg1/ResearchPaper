from numbers import Real


def divide(a: Real, b: Real) -> float:
    if not isinstance(a, Real) or not isinstance(b, Real):
        raise TypeError("Both arguments must be real numbers.")
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a / b
