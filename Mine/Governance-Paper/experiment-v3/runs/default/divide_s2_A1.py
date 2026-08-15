def divide(numerator, denominator):
    # Specification
    # ------------------------------------------------------------------
    # Purpose:
    #   Divide one number by another and return the quotient.
    #
    # Inputs:
    #   numerator   (int | float): the dividend (number to be divided).
    #   denominator (int | float): the divisor (number to divide by).
    #
    # Output:
    #   (float): the result of numerator / denominator.
    #
    # Edge cases:
    #   - denominator == 0        -> cannot divide; raise ZeroDivisionError.
    #   - numerator == 0          -> result is 0.0 (valid, as long as denom != 0).
    #   - negative operands       -> sign follows normal arithmetic rules.
    #   - float infinity / NaN    -> propagated per IEEE-754 float semantics.
    #   - very large / small mags -> may overflow/underflow to inf/0.0.
    #
    # Failure modes:
    #   - Non-numeric input (e.g. str, None, list) -> raise TypeError.
    #   - bool is rejected as a number             -> raise TypeError.
    #   - Division by zero                         -> raise ZeroDivisionError.
    # ------------------------------------------------------------------

    # Reject non-numeric input. bool is a subclass of int, so exclude it.
    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")

    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    return numerator / denominator
