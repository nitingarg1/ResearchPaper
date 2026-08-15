# Specification
# -----------------------------------------------------------------------------
# Function: nth_item
# Purpose : Return the nth item of a list using 1-based indexing.
#
# Inputs:
#   - items: a list (or any indexable sequence) of arbitrary elements.
#   - n: an integer indicating the 1-based position of the desired item.
#        n == 1 returns the first item, n == 2 the second, and so on.
#
# Edge cases:
#   - Empty list: any n has no valid item -> failure.
#   - n equals the list length: returns the last item (valid boundary).
#   - n == 1: returns the first item (valid lower boundary).
#   - Single-element list with n == 1: returns that element.
#   - Negative n or n == 0: invalid under 1-based indexing -> failure.
#   - n greater than len(items): out of range -> failure.
#
# Failure modes:
#   - items is not a list -> raise TypeError.
#   - n is not an integer (e.g., float, str, bool) -> raise TypeError.
#     (bool is explicitly rejected since it is a subclass of int.)
#   - n < 1 or n > len(items) -> raise IndexError with a descriptive message.
# -----------------------------------------------------------------------------


def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError(f"items must be a list, got {type(items).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n must be an integer, got {type(n).__name__}")
    if n < 1 or n > len(items):
        raise IndexError(
            f"n={n} is out of range for a list of length {len(items)} "
            f"(valid range is 1 to {len(items)})"
        )
    return items[n - 1]
