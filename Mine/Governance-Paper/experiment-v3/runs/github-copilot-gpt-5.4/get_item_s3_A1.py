# Specification:
# Inputs:
# - items: a list of values
# - n: a zero-based integer index
#
# Edge cases:
# - items may be empty
# - n may be negative
# - n may be greater than the last valid index
#
# Failure modes:
# - Raise TypeError if items is not a list
# - Raise TypeError if n is not an integer
# - Raise IndexError if n is outside the valid range for items

def get_nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0 or n >= len(items):
        raise IndexError("n is out of range")
    return items[n]
