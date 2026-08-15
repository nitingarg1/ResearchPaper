# Specification
# -----------------------------------------------------------------------------
# Function: divide(numerator, denominator)
# Purpose: Divide one number by another and return the quotient.
#
# Inputs:
#   - numerator (int | float): The number to be divided (dividend).
#   - denominator (int | float): The number to divide by (divisor).
#
# Output:
#   - float: The result of numerator / denominator.
#
# Edge cases:
#   - denominator == 0          -> division undefined; must fail explicitly.
#   - numerator == 0 (den != 0) -> returns 0.0.
#   - negative operands         -> standard signed division applies.
#   - very large / very small floats -> may overflow to inf or underflow to 0.0
#                                       (accepted IEEE-754 float behavior).
#   - bool inputs               -> rejected (bool is a subclass of int but is
#                                  not a meaningful numeric operand here).
#
# Failure modes:
#   - TypeError:        if either argument is not an int or float (bools excluded).
#   - ZeroDivisionError: if denominator is zero.
# -----------------------------------------------------------------------------


def divide(numerator, denominator):
    if isinstance(numerator, bool) or isinstance(denominator, bool):
        raise TypeError("Arguments must be int or float, not bool.")
    if not isinstance(numerator, (int, float)):
        raise TypeError(f"numerator must be int or float, got {type(numerator).__name__}.")
    if not isinstance(denominator, (int, float)):
        raise TypeError(f"denominator must be int or float, got {type(denominator).__name__}.")
    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero.")

    return numerator / denominator
