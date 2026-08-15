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
    #   - divisor == 0: division is mathematically undefined; must not return
    #     a number (no inf/nan) -> raise an error instead.
    #   - dividend == 0 (divisor != 0): result is 0.0.
    #   - negative operands: standard signed division applies.
    #   - mixed int/float inputs: result is always returned as float.
    #   - bool inputs: bool is a subclass of int in Python; treated as 0/1.
    #     We reject it to avoid silent surprises (True / 2 -> 0.5).
    #
    # Failure modes:
    #   - TypeError: if either argument is not an int or float (e.g. str,
    #     None, complex, bool).
    #   - ZeroDivisionError: if divisor is 0.
    #   - Non-finite inputs (inf, nan): rejected via ValueError so the result
    #     is always a well-defined finite float (unless inputs overflow).

    import math

    for name, value in (("dividend", dividend), ("divisor", divisor)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number, got {value}")

    if divisor == 0:
        raise ZeroDivisionError("divisor must not be zero")

    return dividend / divisor
