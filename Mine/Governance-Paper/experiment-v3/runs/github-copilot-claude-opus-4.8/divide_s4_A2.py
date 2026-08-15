def divide(numerator, denominator):
    """
    Divide numerator by denominator.

    Reasoning about edge cases and failure modes:
    1. denominator == 0 -> ZeroDivisionError. Catch it and raise a clear error
       (or you could return None/inf; here we raise a descriptive ValueError).
    2. Non-numeric inputs (str, None, etc.) -> TypeError. Validate up front so the
       failure message is clear instead of a confusing operator error.
    3. bool is a subtype of int in Python (True == 1). Usually acceptable, but
       passing True as denominator silently means "divide by 1"; we allow ints/
       floats and reject bool explicitly to avoid surprises.
    4. float quirks: division by very small floats can overflow to inf; 0.0 and
       -0.0 both count as zero division. inf/nan inputs propagate per IEEE-754.
    5. int / int returns a float (true division). If integer (floor) division is
       desired that's a different operation; we stick to true division here.
    6. Very large ints divide fine (arbitrary precision), but converting to float
       result may overflow -> OverflowError; let it propagate as it's informative.
    """
    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")

    if denominator == 0:
        raise ValueError("denominator must not be zero")

    return numerator / denominator
