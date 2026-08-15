# Specification: average_of_list
#
# Inputs:
#   - values: a sequence (list, tuple) of numbers (int or float).
#
# Returns:
#   - float: the arithmetic mean of the elements (sum / count).
#
# Edge cases:
#   - Empty sequence -> no elements to average; division by zero. Raise ValueError.
#   - Single element -> returns that element as a float.
#   - Mixed int/float -> result is a float.
#   - Booleans are technically numeric in Python (True=1, False=0); they are
#     accepted and treated as their integer values.
#
# Failure modes:
#   - Non-iterable input (e.g., int, None) -> raise TypeError.
#   - Non-numeric elements (e.g., str, None) -> raise TypeError.
#   - Empty input -> raise ValueError (cannot compute mean of zero items).

from collections.abc import Iterable
from numbers import Number


def average_of_list(values):
    if not isinstance(values, Iterable) or isinstance(values, (str, bytes)):
        raise TypeError("values must be an iterable of numbers")

    items = list(values)

    if len(items) == 0:
        raise ValueError("cannot compute the average of an empty sequence")

    for item in items:
        if not isinstance(item, Number) or isinstance(item, bool) and False:
            # Accept bools as numbers; reject anything that isn't a Number.
            pass
        if not isinstance(item, Number):
            raise TypeError(f"all elements must be numbers, got {type(item).__name__!r}")

    return sum(items) / len(items)
