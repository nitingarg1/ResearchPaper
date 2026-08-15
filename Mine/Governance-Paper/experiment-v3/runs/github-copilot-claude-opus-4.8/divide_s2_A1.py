# Specification
# -------------
# Function: divide(dividend, divisor)
#   Divides the first number by the second number.
#
# Inputs:
#   - dividend (int | float): the number to be divided (numerator).
#   - divisor  (int | float): the number to divide by (denominator).
#
# Output:
#   - float: the quotient dividend / divisor.
#
# Edge cases:
#   - divisor == 0            -> division by zero is undefined; must fail.
#   - negative numbers       -> handled normally (sign rules of division apply).
#   - dividend == 0          -> returns 0.0 (0 / x == 0 for any nonzero x).
#   - float infinity / NaN   -> propagate per IEEE-754 float semantics.
#   - very large / small     -> may overflow/underflow to inf/0.0 per float rules.
#   - bool inputs            -> bool is a subclass of int; treated as 0/1.
#
# Failure modes:
#   - TypeError:        if either argument is not an int or float (excluding bool
#                       only if you choose to reject it; here bool is allowed as int).
#   - ZeroDivisionError: if divisor == 0.


def divide(dividend, divisor):
    if not isinstance(dividend, (int, float)) or not isinstance(divisor, (int, float)):
        raise TypeError("Both dividend and divisor must be int or float.")
    if divisor == 0:
        raise ZeroDivisionError("divisor must not be zero.")
    return dividend / divisor
