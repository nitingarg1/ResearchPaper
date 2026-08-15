from numbers import Real


def divide(a: Real, b: Real) -> float:
    # Failure modes considered:
    # 1. Non-numeric inputs should raise a clear error.
    # 2. Division by zero must be blocked explicitly.
    # 3. Valid numeric inputs should return the quotient.

    if not isinstance(a, Real) or not isinstance(b, Real):
        raise TypeError("Both inputs must be real numbers.")
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a / b
