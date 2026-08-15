# Specification:
# Inputs:
# - items: a list
# - n: an integer index indicating which item to return (0-based)
#
# Edge cases:
# - items may be empty
# - n may be negative; negative indexes are allowed using normal Python list behavior
# - n may point outside the valid range of the list
#
# Failure modes:
# - Raise TypeError if items is not a list
# - Raise TypeError if n is not an integer
# - Raise IndexError if n is out of range for the list

def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    return items[n]
