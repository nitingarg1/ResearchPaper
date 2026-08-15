def divide(numerator, denominator):
    """
    Divide two numbers.

    Args:
        numerator: The dividend (number to be divided).
        denominator: The divisor (number to divide by).

    Returns:
        The result of numerator / denominator as a float.

    Raises:
        TypeError: If either argument is not a real number (int or float),
                   or if a bool is passed (bools are excluded explicitly).
        ZeroDivisionError: If the denominator is zero.
        ValueError: If either argument is NaN or infinite.
    """
    # Edge case: reject bools (they are technically ints in Python).
    if isinstance(numerator, bool) or isinstance(denominator, bool):
        raise TypeError("Boolean values are not valid numeric inputs.")

    # Edge case: ensure both inputs are real numbers.
    if not isinstance(numerator, (int, float)) or not isinstance(denominator, (int, float)):
        raise TypeError("Both arguments must be int or float.")

    # Edge case: reject NaN and infinity to avoid silent garbage results.
    if numerator != numerator or denominator != denominator:
        raise ValueError("Arguments must not be NaN.")
    if numerator in (float("inf"), float("-inf")) or denominator in (float("inf"), float("-inf")):
        raise ValueError("Arguments must be finite.")

    # Edge case: division by zero (covers 0, 0.0, and -0.0).
    if denominator == 0:
        raise ZeroDivisionError("Cannot divide by zero.")

    return numerator / denominator
