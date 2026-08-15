# Specification
# ------------------------------------------------------------------
# Function: divide(numerator, denominator)
# Purpose:  Divide one number by another and return the quotient.
#
# Inputs:
#   - numerator:   int or float  -> the dividend (number being divided)
#   - denominator: int or float  -> the divisor  (number to divide by)
#
# Output:
#   - float -> the result of numerator / denominator
#
# Edge cases:
#   - denominator == 0           -> division undefined; must be handled
#   - negative numbers           -> normal division, sign follows math rules
#   - numerator == 0             -> result is 0.0 (unless denominator also 0)
#   - float infinity / NaN inputs-> propagate per IEEE 754 (e.g. inf/inf = nan)
#   - very large / very small    -> may overflow to inf or underflow to 0.0
#   - bool inputs                -> bool is a subclass of int, treated as 0/1
#
# Failure modes:
#   - denominator == 0           -> raise ZeroDivisionError with a clear message
#   - non-numeric input (str,    -> raise TypeError with a clear message
#     None, list, complex, etc.)
# ------------------------------------------------------------------


def divide(numerator, denominator):
    # Reject non-numeric inputs. bool is allowed since it is an int subclass.
    # complex is explicitly excluded because "divides two numbers" implies reals.
    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool):
            continue
        if not isinstance(value, (int, float)):
            raise TypeError(
                f"{name} must be an int or float, got {type(value).__name__}"
            )

    # Handle the undefined division-by-zero case explicitly.
    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    return numerator / denominator
