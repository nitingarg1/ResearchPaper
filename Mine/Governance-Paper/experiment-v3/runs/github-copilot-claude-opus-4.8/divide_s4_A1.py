# Specification
# -------------
# Function: divide(dividend, divisor)
# Purpose: Divide one number by another and return the quotient.
#
# Inputs:
#   - dividend: int or float — the number to be divided (numerator).
#   - divisor:  int or float — the number to divide by (denominator).
#
# Output:
#   - float — the result of dividend / divisor.
#
# Edge cases:
#   - divisor == 0            -> division undefined; raise ZeroDivisionError.
#   - Negative operands       -> standard signed division applies (e.g. -6 / 2 == -3.0).
#   - Float operands          -> normal floating-point division (subject to FP rounding).
#   - dividend == 0           -> returns 0.0 (as long as divisor != 0).
#   - Very large / very small magnitudes -> may overflow to inf or underflow to 0.0.
#   - Boolean inputs          -> bool is a subclass of int, so True/False are accepted.
#
# Failure modes:
#   - Non-numeric inputs (str, None, list, etc.) -> raise TypeError.
#   - Division by zero                            -> raise ZeroDivisionError.
#   - bool is intentionally permitted (numeric subclass); reject everything else
#     that is not an int or float.


def divide(dividend, divisor):
    if not isinstance(dividend, (int, float)) or not isinstance(divisor, (int, float)):
        raise TypeError("Both dividend and divisor must be int or float.")
    if divisor == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return dividend / divisor
