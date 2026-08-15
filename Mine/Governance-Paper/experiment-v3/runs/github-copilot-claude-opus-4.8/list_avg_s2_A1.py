# Specification
# -----------------------------------------------------------------------------
# Function: average
# Purpose:  Return the arithmetic mean of a sequence of numbers.
#
# Inputs:
#   values: a sequence (list, tuple, etc.) of numeric items (int or float).
#
# Output:
#   A float: the sum of the items divided by the count of items.
#
# Edge cases:
#   - Empty sequence            -> cannot compute a mean (no items) -> raise.
#   - Single-element sequence   -> returns that element as a float.
#   - Mixed ints and floats     -> handled naturally; result is a float.
#   - Booleans (True/False)     -> are ints in Python (1/0); treated as numeric.
#   - Negative numbers          -> handled normally.
#   - Very large sequences      -> handled; relies on built-in sum().
#
# Failure modes:
#   - Empty input               -> raise ValueError (mean is undefined).
#   - Non-numeric item present  -> raise TypeError (cannot average non-numbers).
#   - Input is not iterable      -> raise TypeError (cannot iterate).
# -----------------------------------------------------------------------------


def average(values):
    items = list(values)  # may raise TypeError if not iterable

    if not items:
        raise ValueError("average() arg is an empty sequence")

    total = 0.0
    for item in items:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(f"average() expects numeric items, got {type(item).__name__}")
        total += item

    return total / len(items)
