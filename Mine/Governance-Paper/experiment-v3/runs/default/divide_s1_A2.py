def divide(numerator, denominator):
    """
    Divide two numbers and return the quotient.

    Edge cases / failure modes considered:
    - denominator == 0: division by zero -> raise ZeroDivisionError with a clear message.
    - Non-numeric inputs (e.g., str, None): arithmetic would raise TypeError -> validate and raise TypeError.
    - bool is a subclass of int; allow it but it behaves as 0/1 (acceptable for division).
    - Floats including inf/nan: allowed; standard IEEE-754 semantics apply
      (e.g., inf/inf -> nan, 1.0/inf -> 0.0). No special handling forced.
    - Very large / very small magnitudes: handled natively by Python; float may overflow to inf.
    - Integer division truncation is avoided by using true division (/), always returning a float
      when ints are involved unless both fit cleanly—Python's / always yields float for ints.
    """
    # Reject types that are not real numbers. bool is allowed (subclass of int).
    if isinstance(numerator, bool) or isinstance(denominator, bool):
        pass  # treat True/False as 1/0
    if not isinstance(numerator, (int, float)) or not isinstance(denominator, (int, float)):
        raise TypeError(
            f"Both arguments must be int or float, got "
            f"{type(numerator).__name__} and {type(denominator).__name__}"
        )

    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    return numerator / denominator
