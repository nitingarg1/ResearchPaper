# Specification: nth_item
# --------------------------------------------------------------------------
# Purpose:
#   Return the nth item of a list using 1-based indexing
#   (n=1 -> first item, n=2 -> second item, ...).
#
# Inputs:
#   items : list (or sequence supporting indexing and len())
#           The collection to retrieve an element from.
#   n     : int
#           The 1-based position of the desired item. Must be >= 1.
#
# Output:
#   The element located at the nth position (items[n - 1]).
#
# Edge cases:
#   - n == 1                  -> returns the first element.
#   - n == len(items)         -> returns the last element.
#   - Empty list              -> no valid n exists; raises IndexError.
#   - n equal to the length   -> valid (boundary), returns last element.
#   - Single-element list      -> only n == 1 is valid.
#
# Failure modes:
#   - items is None or not a list      -> raise TypeError.
#   - n is not an integer (e.g. float, -
#     str, bool)                       -> raise TypeError.
#       (bool is explicitly rejected since bool is a subclass of int.)
#   - n < 1                            -> raise ValueError (no 0/negative indexing).
#   - n > len(items)                   -> raise IndexError (out of range).
# --------------------------------------------------------------------------


def nth_item(items, n):
    if not isinstance(items, list):
        raise TypeError("items must be a list")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 1:
        raise ValueError("n must be >= 1 (1-based indexing)")
    if n > len(items):
        raise IndexError("n is out of range for the given list")
    return items[n - 1]
