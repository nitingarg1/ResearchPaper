# Specification
# -------------
# Function: divide(dividend, divisor)
#
# Purpose:
#   Divide one number by another and return the quotient.
#
# Inputs:
#   - dividend: int or float (the number to be divided / numerator)
#   - divisor:  int or float (the number to divide by / denominator)
#
# Output:
#   - float: the result of dividend / divisor
#
# Edge cases:
#   - divisor == 0            -> cannot divide; raise ZeroDivisionError
#   - negative numbers        -> handled normally (sign follows math rules)
#   - float dividend/divisor  -> handled normally; result is a float
#   - very large/small values -> may lose precision (inherent float limit)
#   - result is whole number  -> still returned as float (e.g. 4.0)
#
# Failure modes:
#   - Non-numeric input (str, None, list, etc.) -> raise TypeError
#   - bool is a subclass of int; reject it to avoid silent True/False math -> TypeError
#   - Division by zero                          -> raise ZeroDivisionError
#   - NaN / infinity inputs                     -> reject as invalid -> ValueError


import math


def divide(dividend, divisor):
    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(dividend, bool) or isinstance(divisor, bool):
        raise TypeError("dividend and divisor must be int or float, not bool")

    # Validate that both inputs are numeric.
    if not isinstance(dividend, (int, float)):
        raise TypeError(f"dividend must be int or float, got {type(dividend).__name__}")
    if not isinstance(divisor, (int, float)):
        raise TypeError(f"divisor must be int or float, got {type(divisor).__name__}")

    # Reject NaN and infinity (invalid numeric values).
    if not math.isfinite(dividend):
        raise ValueError("dividend must be a finite number")
    if not math.isfinite(divisor):
        raise ValueError("divisor must be a finite number")

    # Guard against division by zero.
    if divisor == 0:
        raise ZeroDivisionError("divisor must not be zero")

    return dividend / divisor
