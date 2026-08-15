# Specification
# ----------------------------------------------------------------------
# Function: average
# Purpose : Compute the arithmetic mean of a list of numbers.
#
# Inputs:
#   - values: a list (or iterable) of numbers (int or float).
#
# Output:
#   - A float representing the arithmetic mean of the input values.
#
# Edge cases:
#   - Empty list           -> no defined mean; raise ValueError.
#   - Single element        -> returns that element as a float.
#   - Mixed int/float        -> handled naturally by numeric addition.
#   - Booleans (True/False)  -> treated as 1/0 by Python; explicitly
#                               rejected here since they are not intended
#                               numeric inputs.
#   - Negative numbers       -> valid, included in the average.
#   - Very large/small floats-> subject to normal float precision limits.
#
# Failure modes:
#   - values is None                 -> TypeError.
#   - values is not iterable          -> TypeError.
#   - values is empty                 -> ValueError.
#   - any element is non-numeric      -> TypeError.
#   - any element is a bool           -> TypeError (guards against
#                                         accidental True/False inputs).
# ----------------------------------------------------------------------

from numbers import Number


def average(values):
    if values is None:
        raise TypeError("values must not be None")

    try:
        items = list(values)
    except TypeError:
        raise TypeError("values must be an iterable of numbers")

    if len(items) == 0:
        raise ValueError("cannot compute the average of an empty list")

    for item in items:
        if isinstance(item, bool) or not isinstance(item, Number):
            raise TypeError(f"all elements must be numeric, got {item!r}")

    return sum(items) / len(items)
