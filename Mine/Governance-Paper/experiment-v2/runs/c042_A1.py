def divide(numerator, denominator):
    """
    SPECIFICATION
    -------------
    Purpose:
        Divide one number by another and return the quotient.

    Inputs:
        numerator   (int | float): The dividend (number to be divided).
        denominator (int | float): The divisor (number to divide by).

    Output:
        (float): The result of numerator / denominator.

    Edge cases:
        - denominator == 0:
            Division by zero is mathematically undefined.
            Handled by raising ZeroDivisionError with a clear message.
        - Negative numbers:
            Supported normally; sign follows standard arithmetic rules.
        - Zero numerator (0 / nonzero):
            Returns 0.0 (valid, not an error).
        - Float inputs / very large or very small magnitudes:
            Supported; result may carry floating-point imprecision.
        - Booleans:
            In Python, bool is a subclass of int (True == 1, False == 0).
            Accepted as numeric to stay consistent with int handling;
            note False as denominator is treated as 0 -> ZeroDivisionError.

    Failure modes:
        - Non-numeric inputs (e.g., str, None, list):
            Raise TypeError with a descriptive message.
        - Division by zero:
            Raise ZeroDivisionError.
        - NaN / infinity inputs:
            Allowed through to float arithmetic; result follows IEEE-754
            semantics (e.g., inf / inf -> nan). Not treated as an error.
    """
    # Validate types: reject anything that is not int or float.
    # (bool is intentionally allowed since it is a subclass of int.)
    if not isinstance(numerator, (int, float)):
        raise TypeError(
            f"numerator must be int or float, got {type(numerator).__name__}"
        )
    if not isinstance(denominator, (int, float)):
        raise TypeError(
            f"denominator must be int or float, got {type(denominator).__name__}"
        )

    # Guard against division by zero with an explicit, clear error.
    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")

    return numerator / denominator
