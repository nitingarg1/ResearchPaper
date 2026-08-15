# Specification
# -------------
# Function: nth_item
#
# Purpose:
#   Return the nth item of a list using 1-based indexing
#   (n=1 -> first item, n=2 -> second item, ...).
#
# Inputs:
#   - items: a list (or any sequence supporting len() and integer indexing).
#   - n: an integer, the 1-based position of the desired item.
#
# Edge cases:
#   - Empty list: any n is out of range -> failure.
#   - n == 1: returns the first item.
#   - n == len(items): returns the last item.
#   - Negative or zero n: invalid for 1-based indexing -> failure.
#   - n greater than len(items): out of range -> failure.
#   - Single-element list with n == 1: returns that element.
#
# Failure modes:
#   - items is not a list/sequence -> raise TypeError.
#   - n is not an integer (e.g., float, str) -> raise TypeError.
#   - n < 1 or n > len(items) -> raise IndexError with a clear message.


def nth_item(items, n):
    if not isinstance(items, (list, tuple)):
        raise TypeError(f"items must be a list or tuple, got {type(items).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n must be an integer, got {type(n).__name__}")
    if n < 1 or n > len(items):
        raise IndexError(
            f"n={n} is out of range for a list of length {len(items)} (valid range: 1..{len(items)})"
        )
    return items[n - 1]
