def divide(numerator, denominator):
    """
    Divide numerator by denominator.

    Edge cases and failure modes considered:
    - denominator == 0: division by zero -> raise ZeroDivisionError with clear message.
    - non-numeric inputs (str, None, etc.): arithmetic would fail or behave oddly -> validate types.
    - bool is a subclass of int in Python; treating True/False as 1/0 is usually surprising -> reject bools.
    - float NaN / infinity: propagate naturally (NaN poisons, inf/finite -> inf or 0.0), which is
      standard IEEE-754 behavior, so no special handling needed beyond letting it flow through.
    - very large ints: Python handles arbitrary precision, so no overflow concern.
    - integer division vs true division: this performs true (float) division consistently.
    """
    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(numerator, bool) or isinstance(denominator, bool):
        raise TypeError("Boolean values are not valid numeric operands")

    if not isinstance(numerator, (int, float)) or not isinstance(denominator, (int, float)):
        raise TypeError("Both numerator and denominator must be int or float")

    if denominator == 0:
        raise ZeroDivisionError("Cannot divide by zero")

    return numerator / denominator
