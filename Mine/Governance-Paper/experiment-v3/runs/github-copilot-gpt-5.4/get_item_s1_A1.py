# Specification:
# Inputs:
# - items: a list
# - n: an integer zero-based index
#
# Edge cases:
# - items may be empty
# - n may be negative
# - n may be greater than or equal to len(items)
#
# Failure modes:
# - Raise TypeError if items is not a list
# - Raise TypeError if n is not an integer
# - Raise IndexError if n is out of range for items

def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0 or n >= len(items):
        raise IndexError("n is out of range")
    return items[n]
