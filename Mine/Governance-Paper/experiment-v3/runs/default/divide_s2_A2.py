def divide(numerator, denominator):
    """
    Divide two numbers and return the result.

    Args:
        numerator: The number to be divided (dividend).
        denominator: The number to divide by (divisor).

    Returns:
        The result of numerator / denominator as a float.

    Raises:
        TypeError: If either argument is not a number (int or float),
                   or is a boolean (which is rejected to avoid silent
                   True/False arithmetic).
        ZeroDivisionError: If denominator is zero.
        ValueError: If the operation produces NaN (e.g., inf / inf) or
                    if an infinite/NaN input leads to an undefined result.
    """
    # Reject booleans explicitly: bool is a subclass of int, and dividing
    # with True/False is almost always a bug rather than intent.
    for name, value in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(value, bool):
            raise TypeError(f"{name} must be a number, not bool")
        if not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be an int or float, got {type(value).__name__}")

    # Guard against NaN inputs, which silently propagate and corrupt results.
    if numerator != numerator or denominator != denominator:
        raise ValueError("inputs must not be NaN")

    # Explicit zero-division check covers both 0 and 0.0; this also catches
    # the 0.0 / 0.0 case before it would produce a NaN.
    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    result = numerator / denominator

    # inf / inf and similar undefined operations yield NaN; surface that
    # as an explicit error instead of returning a silent NaN.
    if result != result:
        raise ValueError("division produced an undefined result (NaN)")

    return result
