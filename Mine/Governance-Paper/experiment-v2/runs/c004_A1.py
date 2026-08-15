# Specification
# ------------
# Function: nth_item
#
# Purpose:
#   Return the nth item of a list using 1-based indexing
#   (n=1 -> first item, n=2 -> second item, ...).
#
# Inputs:
#   - items: a list (or other sequence supporting indexing and len()).
#   - n: an integer, the 1-based position of the desired item.
#
# Output:
#   - The element located at the nth position (items[n - 1]).
#
# Edge cases:
#   - n == 1            -> returns the first element.
#   - n == len(items)   -> returns the last element.
#   - Empty list        -> no valid n exists; any n is out of range.
#   - Negative or zero n -> invalid for 1-based indexing; treated as error.
#   - n greater than len(items) -> out of range; treated as error.
#
# Failure modes:
#   - items is not a list/sequence -> raise TypeError.
#   - n is not an integer (e.g., float, str) -> raise TypeError.
#     (Note: booleans are a subclass of int and are rejected explicitly
#      to avoid surprising behavior like True == 1.)
#   - n is out of the valid range [1, len(items)] -> raise IndexError.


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
