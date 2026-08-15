# Specification
# -------------
# Function: nth_item(items, n)
# Purpose: Return the nth item of a list using 1-based indexing
#          (n=1 returns the first item, n=2 the second, etc.).
#
# Inputs:
#   - items: a list (or sequence) of arbitrary elements.
#   - n: an integer, the 1-based position of the item to return.
#
# Output:
#   - The element located at position n (1-based) in items.
#
# Edge cases:
#   - n == 1            -> first element.
#   - n == len(items)   -> last element.
#   - Empty list        -> no valid item; failure.
#   - n out of range    -> n < 1 or n > len(items); failure.
#   - Negative n        -> treated as out of range; NOT Python-style
#                          negative indexing, to keep the contract simple.
#
# Failure modes:
#   - items is not a list/sequence supporting len() and indexing
#       -> raise TypeError.
#   - n is not an integer (bool is rejected too, since bool is an int
#     subclass but is not a meaningful position) -> raise TypeError.
#   - n is out of the valid range [1, len(items)] -> raise IndexError.


def nth_item(items, n):
    if isinstance(items, str) or not hasattr(items, "__len__") or not hasattr(items, "__getitem__"):
        raise TypeError("items must be a non-string sequence (e.g., a list)")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 1 or n > len(items):
        raise IndexError(f"n={n} is out of range for a sequence of length {len(items)}")
    return items[n - 1]
