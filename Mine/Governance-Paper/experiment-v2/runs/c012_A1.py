# Specification
# --------------
# Function: divide(numerator, denominator)
#
# Inputs:
#   - numerator (int | float): the number to be divided (dividend)
#   - denominator (int | float): the number to divide by (divisor)
#
# Output:
#   - float: the result of numerator / denominator
#
# Edge cases:
#   - denominator == 0           -> cannot divide; raise ZeroDivisionError
#   - numerator == 0 (denom !=0) -> returns 0.0 (valid)
#   - negative values            -> sign handled normally by division
#   - very large / very small    -> may lose precision or overflow to inf (Python float limits)
#   - bool inputs (True/False)   -> bool is a subclass of int; treated as 1/0 unless rejected
#
# Failure modes:
#   - non-numeric input (str, None, list, etc.) -> raise TypeError
#   - division by zero                          -> raise ZeroDivisionError
#   - NaN input                                 -> propagates as NaN (no exception)


def divide(numerator, denominator):
    # Reject non-numeric types. Exclude bool explicitly to avoid treating
    # True/False as 1/0, which is almost always a caller mistake.
    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")

    # Guard against division by zero with a clear error.
    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    return numerator / denominator
