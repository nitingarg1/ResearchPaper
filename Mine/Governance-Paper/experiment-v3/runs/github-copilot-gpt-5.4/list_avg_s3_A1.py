# Specification:
# Inputs:
# - values: a list of numeric items (int or float).
#
# Edge cases:
# - Empty list: no average exists.
# - Single-item list: return that item as the average.
# - Mixed ints/floats: return a float result when needed.
#
# Failure modes:
# - Raise TypeError if values is not a list.
# - Raise TypeError if any item is not numeric.
# - Raise ValueError if the list is empty.

def average(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list")
    if not values:
        raise ValueError("values must not be empty")
    if not all(isinstance(item, (int, float)) for item in values):
        raise TypeError("all items in values must be numeric")

    return sum(values) / len(values)
