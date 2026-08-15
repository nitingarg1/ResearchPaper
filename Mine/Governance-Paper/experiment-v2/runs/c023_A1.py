# Specification
# -------------
# Function: average
#
# Inputs:
#   - values: a sequence (list, tuple) of numbers (int or float).
#
# Output:
#   - A float representing the arithmetic mean of the numbers.
#
# Edge cases:
#   - Single-element list: returns that element as a float.
#   - List containing negative numbers: handled normally.
#   - List containing floats and ints mixed: handled normally.
#   - Booleans (True/False) are technically ints in Python; treated as 1/0.
#
# Failure modes:
#   - Empty list: cannot compute an average (division by zero) -> raise ValueError.
#   - Non-iterable input (e.g., None, int): -> raise TypeError.
#   - Non-numeric elements (e.g., strings): -> raise TypeError.

from collections.abc import Iterable
from numbers import Number


def average(values):
    if isinstance(values, (str, bytes)) or not isinstance(values, Iterable):
        raise TypeError("average() expects an iterable of numbers")

    values = list(values)

    if len(values) == 0:
        raise ValueError("average() arg is an empty sequence")

    total = 0.0
    for v in values:
        if isinstance(v, bool) or not isinstance(v, Number):
            raise TypeError(f"average() expects numeric elements, got {type(v).__name__}")
        total += v

    return total / len(values)
