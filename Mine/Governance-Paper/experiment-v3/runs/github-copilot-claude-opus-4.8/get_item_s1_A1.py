# Specification
# ------------------------------------------------------------------
# Function: nth_item
#
# Purpose:
#   Return the nth item of a list using 1-based indexing
#   (n=1 -> first item, n=2 -> second item, ...).
#
# Inputs:
#   - items: a list (any element type). Must be a list instance.
#   - n: an integer, the 1-based position of the desired item.
#
# Edge cases:
#   - Empty list: any n is out of range -> failure.
#   - n == 1: returns the first element.
#   - n == len(items): returns the last (valid) element.
#   - Single-element list with n == 1: returns that element.
#   - Negative or zero n: invalid for 1-based indexing -> failure.
#   - n greater than len(items): out of range -> failure.
#   - Elements that are themselves None/falsy are returned as-is
#     (no special treatment).
#
# Failure modes:
#   - items is not a list                  -> TypeError
#   - n is not an integer (bool excluded)  -> TypeError
#   - n < 1 or n > len(items)              -> IndexError
# ------------------------------------------------------------------


def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError(f"items must be a list, got {type(items).__name__}")
    # bool is a subclass of int; exclude it explicitly.
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n must be an integer, got {type(n).__name__}")
    if n < 1 or n > len(items):
        raise IndexError(f"n={n} is out of range for list of length {len(items)}")
    return items[n - 1]
