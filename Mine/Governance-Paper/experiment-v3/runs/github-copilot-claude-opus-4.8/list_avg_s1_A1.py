# Specification
# -----------------------------------------------------------------------------
# Function: average
# Purpose: Return the arithmetic mean of a list of numbers.
#
# Inputs:
#   - values: a list (or iterable) of numeric items (int or float).
#
# Output:
#   - A float representing the arithmetic mean of the items.
#
# Edge cases:
#   - Empty list: no meaningful average exists -> raise ValueError.
#   - Single element: average is that element's value.
#   - Mixed int/float: result is promoted to float.
#   - Booleans: bool is a subclass of int in Python; treated as 0/1 unless
#     explicitly rejected. We reject them to avoid silent surprises.
#
# Failure modes:
#   - values is None or not iterable -> raise TypeError.
#   - Any item is non-numeric (e.g., str, None) -> raise TypeError.
#   - values is empty -> raise ValueError (cannot divide by zero).
# -----------------------------------------------------------------------------


def average(values):
    if values is None:
        raise TypeError("values must be an iterable, got None")

    try:
        items = list(values)
    except TypeError:
        raise TypeError("values must be iterable")

    if len(items) == 0:
        raise ValueError("cannot compute the average of an empty list")

    total = 0.0
    for item in items:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(f"all items must be numeric, got {type(item).__name__}")
        total += item

    return total / len(items)
