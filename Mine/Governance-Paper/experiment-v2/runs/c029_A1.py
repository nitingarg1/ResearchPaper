import math


def square_root(value):
    """
    SPECIFICATION
    =============

    Purpose:
        Compute the non-negative (principal) square root of a real number.

    Inputs:
        value : int or float
            The number whose square root is requested.

    Output:
        float
            The principal (non-negative) square root of `value`.

    Edge cases:
        - value == 0        -> returns 0.0
        - value == 1        -> returns 1.0
        - perfect squares   -> returns exact float (e.g. 4 -> 2.0)
        - very large values -> handled by float math; may lose precision
        - very small positive values (e.g. 1e-300) -> returns a small float
        - bool input (True/False are ints in Python) -> treated as 1/0

    Failure modes:
        - value < 0         -> raises ValueError (no real square root)
        - non-numeric type  -> raises TypeError (e.g. str, None, list)
        - NaN input         -> raises ValueError (undefined result)
        - +inf input        -> returns inf (consistent with math semantics)
    """
    # Reject non-numeric types. Exclude bool? Spec allows bool as int,
    # so we only block types that are not int/float.
    if isinstance(value, bool):
        value = int(value)
    if not isinstance(value, (int, float)):
        raise TypeError(f"Expected int or float, got {type(value).__name__}")

    # NaN is not orderable; detect and reject explicitly.
    if math.isnan(value):
        raise ValueError("Cannot compute square root of NaN")

    # Negative numbers have no real square root.
    if value < 0:
        raise ValueError(f"Cannot compute square root of negative number: {value}")

    # math.sqrt correctly returns inf for +inf and exact values for perfect squares.
    return math.sqrt(value)
