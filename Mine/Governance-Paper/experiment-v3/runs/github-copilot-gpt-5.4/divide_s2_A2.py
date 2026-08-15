def divide(a, b):
    # Edge cases considered:
    # 1. Non-numeric inputs should fail clearly.
    # 2. Division by zero must raise an error.
    # 3. Valid ints/floats should return the normal Python quotient.

    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("Both arguments must be int or float.")
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a / b
