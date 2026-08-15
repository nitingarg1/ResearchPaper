# Specification:
# Inputs:
# - items: a list of values
# - n: an integer index, using Python's zero-based indexing
#
# Edge cases:
# - items may be empty
# - n may be negative; negative indices count from the end, like normal Python lists
# - n may refer to the first or last valid item
#
# Failure modes:
# - Raise TypeError if items is not a list
# - Raise TypeError if n is not an integer
# - Raise IndexError if n is outside the valid range for the list

def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < -len(items) or n >= len(items):
        raise IndexError("n is out of range")
    return items[n]
