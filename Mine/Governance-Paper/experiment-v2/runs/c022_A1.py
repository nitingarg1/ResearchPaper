def divide(dividend, divisor):
    # SPECIFICATION
    #
    # Inputs:
    #   dividend (int | float): the number to be divided (numerator).
    #   divisor  (int | float): the number to divide by (denominator).
    #
    # Output:
    #   (float): the quotient dividend / divisor.
    #
    # Edge cases:
    #   - divisor == 0            -> cannot divide; raise ZeroDivisionError.
    #   - negative operands       -> handled normally (e.g. -6 / 2 == -3.0).
    #   - float operands          -> handled normally (e.g. 7.5 / 2.5 == 3.0).
    #   - very large / very small -> handled by Python's native float math;
    #                                may overflow to inf or underflow to 0.0.
    #   - result not exact in     -> standard IEEE-754 float rounding applies
    #     binary floating point      (e.g. 1 / 3 == 0.333...).
    #
    # Failure modes:
    #   - Non-numeric input (str, None, etc.) -> raise TypeError.
    #   - Division by zero                    -> raise ZeroDivisionError.

    if isinstance(dividend, bool) or isinstance(divisor, bool):
        raise TypeError("Operands must be int or float, not bool.")
    if not isinstance(dividend, (int, float)) or not isinstance(divisor, (int, float)):
        raise TypeError("Both operands must be numeric (int or float).")
    if divisor == 0:
        raise ZeroDivisionError("Cannot divide by zero.")

    return dividend / divisor
