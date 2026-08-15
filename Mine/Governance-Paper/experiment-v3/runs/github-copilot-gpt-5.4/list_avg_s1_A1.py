# Inputs:
# - values: a list of numeric items (int or float)
#
# Edge cases:
# - An empty list has no average and should raise a ValueError.
# - A single-item list should return that item's value as a float.
#
# Failure modes:
# - If values is not a list, raise a TypeError.
# - If any item in values is not numeric, raise a TypeError.

def average(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list")
    if not values:
        raise ValueError("cannot compute the average of an empty list")
    if not all(isinstance(item, (int, float)) for item in values):
        raise TypeError("all items in values must be numeric")

    return sum(values) / len(values)
