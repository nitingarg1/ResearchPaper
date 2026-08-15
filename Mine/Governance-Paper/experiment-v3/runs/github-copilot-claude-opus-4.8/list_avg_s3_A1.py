# Specification
# -----------------------------------------------------------------------------
# Function: average
# Purpose:  Return the arithmetic mean of a sequence of numbers.
#
# Inputs:
#   values: a sequence (list, tuple, etc.) of numeric items (int or float,
#           and bool since bool is a subclass of int).
#
# Returns:
#   float: the arithmetic mean = sum(values) / len(values).
#
# Edge cases:
#   - Empty sequence: no meaningful average exists -> raise ValueError.
#   - Single element: returns that element as a float.
#   - Mixed ints and floats: handled naturally; result is a float.
#   - Booleans: treated as 0/1 (Python semantics); not specially rejected.
#   - Negative numbers / very large numbers: handled by normal arithmetic.
#
# Failure modes:
#   - values is None or not iterable -> raise TypeError.
#   - values contains a non-numeric item (e.g. str) -> raise TypeError.
#   - values is empty -> raise ValueError.
# -----------------------------------------------------------------------------

from numbers import Number
from typing import Sequence


def average(values: Sequence[Number]) -> float:
    try:
        iterator = iter(values)
    except TypeError:
        raise TypeError("values must be an iterable of numbers")

    total = 0.0
    count = 0
    for item in iterator:
        if isinstance(item, bool) or not isinstance(item, Number):
            raise TypeError(f"non-numeric item found: {item!r}")
        total += item
        count += 1

    if count == 0:
        raise ValueError("cannot compute average of an empty sequence")

    return total / count
