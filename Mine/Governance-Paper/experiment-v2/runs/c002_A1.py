def divide(numerator, denominator):
    # Specification
    # -------------
    # Inputs:
    #   numerator   (int | float): the dividend.
    #   denominator (int | float): the divisor.
    #
    # Returns:
    #   float: the result of numerator / denominator.
    #
    # Edge cases:
    #   - denominator == 0           -> raise ZeroDivisionError (division undefined).
    #   - negative operands          -> handled normally; sign follows math rules.
    #   - one operand is 0 (num=0)   -> returns 0.0.
    #   - float operands / results   -> supported (e.g. 1 / 3 -> 0.333...).
    #   - bool inputs                -> rejected (bool is a subclass of int but
    #                                    not a meaningful number here).
    #
    # Failure modes:
    #   - non-numeric input (str, None, list, etc.) -> raise TypeError.
    #   - denominator is zero                       -> raise ZeroDivisionError.
    #   - result is non-finite (inf/-inf/nan) due
    #     to float inputs                           -> raise ValueError.

    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")

    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    result = numerator / denominator

    if result != result or result in (float("inf"), float("-inf")):
        raise ValueError("division produced a non-finite result")

    return result
