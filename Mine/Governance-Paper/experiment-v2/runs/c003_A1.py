# Specification
# -------------
# Function: average(values)
#
# Purpose:
#   Compute the arithmetic mean (average) of a list of numbers.
#
# Inputs:
#   values : a sequence (list/tuple) of numbers (int or float).
#
# Output:
#   float : the arithmetic mean of the elements.
#
# Edge cases:
#   - Empty list                  -> raise ValueError (mean is undefined).
#   - Single element              -> returns that element as a float.
#   - Mix of ints and floats      -> returns a float.
#   - Negative numbers            -> handled normally.
#   - Very large lists            -> handled normally (sum may grow large).
#   - Boolean values (True/False) -> treated as 1/0 by Python; excluded here
#                                    to avoid silent surprises.
#
# Failure modes:
#   - values is None              -> raise TypeError.
#   - values is not iterable      -> raise TypeError.
#   - any element is non-numeric  -> raise TypeError.
#   - values is empty             -> raise ValueError.


def average(values):
    if values is None:
        raise TypeError("values must not be None")

    try:
        iterator = iter(values)
    except TypeError:
        raise TypeError("values must be an iterable of numbers")

    total = 0.0
    count = 0
    for item in iterator:
        # Exclude bool explicitly: bool is a subclass of int.
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(f"all elements must be numbers, got {type(item).__name__}")
        total += item
        count += 1

    if count == 0:
        raise ValueError("cannot compute the average of an empty list")

    return total / count
