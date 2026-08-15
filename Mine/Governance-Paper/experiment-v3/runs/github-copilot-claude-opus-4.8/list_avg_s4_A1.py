# Specification
# -------------
# Function: average(values)
#
# Inputs:
#   - values: an iterable (list, tuple, etc.) of numbers (int or float).
#
# Edge cases:
#   - Empty list: no elements to average -> undefined mathematically.
#   - Single element: average equals that element.
#   - Mixed int/float: result should be a float.
#   - Booleans: technically int subclasses; treated as 0/1 (caller's risk).
#   - Very large lists / large values: rely on Python's arbitrary-precision
#     ints and float range; potential floating-point rounding for floats.
#
# Failure modes:
#   - values is None or not iterable -> raise TypeError.
#   - values contains a non-numeric element -> raise TypeError.
#   - values is empty -> raise ValueError (cannot divide by zero).
#
# Returns:
#   - float: the arithmetic mean of the elements.

def average(values):
    if values is None:
        raise TypeError("values must be an iterable, got None")

    try:
        items = list(values)
    except TypeError:
        raise TypeError("values must be an iterable")

    if len(items) == 0:
        raise ValueError("cannot compute the average of an empty list")

    total = 0.0
    for item in items:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(f"all elements must be numbers, got {type(item).__name__}")
        total += item

    return total / len(items)
