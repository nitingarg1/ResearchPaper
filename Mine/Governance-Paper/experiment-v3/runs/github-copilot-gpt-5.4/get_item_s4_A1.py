# Specification:
# Inputs:
# - items: a list of values.
# - n: a 1-based integer position (1 returns the first item).
#
# Edge cases:
# - If items is empty, no item can be returned.
# - If n is 1, return the first item.
# - If n is equal to len(items), return the last item.
#
# Failure modes:
# - Raise TypeError if items is not a list.
# - Raise TypeError if n is not an integer.
# - Raise IndexError if n is less than 1 or greater than len(items).

def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 1 or n > len(items):
        raise IndexError("n is out of range")
    return items[n - 1]
