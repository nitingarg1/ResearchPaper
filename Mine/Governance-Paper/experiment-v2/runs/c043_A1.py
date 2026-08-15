# Specification
# -------------
# Function: average(values)
#
# Inputs:
#   - values: an iterable (e.g., list, tuple) of numbers (int or float).
#
# Returns:
#   - float: the arithmetic mean of the numbers in `values`.
#
# Edge cases:
#   - Empty input: there is no defined average -> raise ValueError.
#   - Single element: returns that element as a float.
#   - Mixed int/float: handled naturally by Python numeric arithmetic.
#   - bool values: bool is a subclass of int in Python; treated as 0/1.
#     (Allowed here; documented behavior.)
#
# Failure modes:
#   - values is None or not iterable -> raise TypeError.
#   - Any element is non-numeric (str, None, etc.) -> raise TypeError.

from collections.abc import Iterable
from numbers import Number


def average(values):
    """Return the arithmetic mean of a sequence of numbers."""
    if not isinstance(values, Iterable):
        raise TypeError(f"Expected an iterable, got {type(values).__name__}")

    items = list(values)

    if not items:
        raise ValueError("Cannot compute the average of an empty sequence")

    total = 0.0
    for item in items:
        if not isinstance(item, Number) or isinstance(item, complex):
            raise TypeError(f"Expected real numbers, got {type(item).__name__}")
        total += item

    return total / len(items)
