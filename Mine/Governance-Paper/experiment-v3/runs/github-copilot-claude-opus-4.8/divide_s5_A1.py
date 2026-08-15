# Specification
# -----------------------------------------------------------------------------
# Function: divide(dividend, divisor)
#   Divides one number by another and returns the quotient.
#
# Inputs:
#   - dividend (int | float): the number to be divided (numerator).
#   - divisor  (int | float): the number to divide by (denominator).
#
# Output:
#   - (float): the result of dividend / divisor.
#
# Edge cases:
#   - divisor == 0            -> cannot divide by zero; raise ZeroDivisionError.
#   - negative numbers        -> handled normally (sign rules apply).
#   - dividend == 0           -> returns 0.0 (provided divisor != 0).
#   - float inputs            -> supported; result is a float.
#   - bool inputs             -> bool is a subclass of int in Python; rejected
#                                here to avoid silent surprises (True/False as
#                                numbers is usually a bug, not intent).
#   - very large / very small -> may produce float inf or precision loss; this
#                                is inherent to floating-point arithmetic.
#
# Failure modes:
#   - Non-numeric input (str, None, list, etc.) -> raise TypeError.
#   - Division by zero                          -> raise ZeroDivisionError.
#   - float('inf') / float('inf')               -> yields nan (IEEE-754); this
#                                                  is allowed to propagate.
# -----------------------------------------------------------------------------


def divide(dividend, divisor):
    # Reject booleans explicitly (bool is a subclass of int).
    if isinstance(dividend, bool) or isinstance(divisor, bool):
        raise TypeError("Boolean values are not accepted as numeric input.")

    # Validate that both inputs are real numbers (int or float).
    if not isinstance(dividend, (int, float)):
        raise TypeError(f"dividend must be int or float, got {type(dividend).__name__}.")
    if not isinstance(divisor, (int, float)):
        raise TypeError(f"divisor must be int or float, got {type(divisor).__name__}.")

    # Guard against division by zero.
    if divisor == 0:
        raise ZeroDivisionError("Cannot divide by zero.")

    # Perform the division (always returns a float).
    return dividend / divisor
