# SPECIFICATION
# ----------------------------------------------------------------------
# Function: average(values)
#
# INPUTS:
#   - values: an iterable (e.g., list, tuple) of numbers (int or float).
#
# OUTPUT:
#   - A float representing the arithmetic mean of the input numbers.
#
# EDGE CASES:
#   - Empty list/iterable        -> cannot compute mean (no elements).
#   - Single element             -> returns that element as a float.
#   - Mixed ints and floats      -> returns float result.
#   - Negative numbers           -> handled normally (sum can be negative).
#   - Booleans (True/False)      -> excluded; treated as non-numeric to
#                                   avoid silent counting as 1/0.
#   - Very large/small values    -> relies on Python's arbitrary-precision
#                                   ints and float range; may lose float
#                                   precision for extreme magnitudes.
#
# FAILURE MODES:
#   - values is None             -> raise TypeError.
#   - values is not iterable     -> raise TypeError.
#   - any element is non-numeric -> raise TypeError (no silent skipping).
#   - values is empty            -> raise ValueError (mean is undefined).
# ----------------------------------------------------------------------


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
        # Reject booleans explicitly (bool is a subclass of int).
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(f"all elements must be numeric, got {item!r}")
        total += item
        count += 1

    if count == 0:
        raise ValueError("cannot compute the average of an empty sequence")

    return total / count
