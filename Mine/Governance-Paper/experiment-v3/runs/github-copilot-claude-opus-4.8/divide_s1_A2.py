def divide(numerator, denominator):
    """
    Divide numerator by denominator.

    Reasoning about edge cases and failure modes:
    - denominator == 0: division by zero -> raise ValueError (or ZeroDivisionError);
      we surface a clear ValueError so callers get an explicit, actionable error.
    - Non-numeric inputs (str, None, etc.): arithmetic would raise an obscure
      TypeError; validate up front and raise a clear TypeError.
    - bool is a subclass of int in Python; True/False would silently act as 1/0.
      Reject bool to avoid surprising behavior.
    - float('nan'), float('inf'): valid floats but produce nan/inf results;
      reject them so the function never returns a non-finite value silently.
    - Very large / very small magnitudes: normal float division may overflow to
      inf or underflow to 0.0; we let Python's float rules apply but guard the
      inputs against non-finite values (above).
    - Mixed int/float: handled naturally by Python; result is a float when needed.
    - Floating-point precision: division is inherently imprecise for some values
      (e.g., 0.1); that is expected and not treated as an error.
    """
    import math

    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool):
            raise TypeError(f"{name} must be a real number, not bool")
        if not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a real number, got {type(value).__name__}")
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number, got {value!r}")

    if denominator == 0:
        raise ValueError("denominator must not be zero")

    return numerator / denominator
