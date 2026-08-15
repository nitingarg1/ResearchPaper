# Specification
# ------------
# Function: nth_item
#
# Purpose:
#   Return the nth item of a list using 1-based indexing
#   (n=1 returns the first element, n=2 the second, etc.).
#
# Inputs:
#   - items: a list (or sequence) of arbitrary elements.
#   - n: an integer, the 1-based position of the item to return.
#
# Edge cases:
#   - n == 1            -> returns the first element.
#   - n == len(items)   -> returns the last element.
#   - Negative n        -> 1-based-from-end is NOT supported; treated as invalid.
#   - n == 0            -> invalid (1-based indexing has no position 0).
#   - Empty list        -> any n is out of range; raises IndexError.
#   - items with a single element, n == 1 -> returns that element.
#
# Failure modes (explicit, fail-loud — no silent None):
#   - items is not a list/sequence            -> TypeError.
#   - n is not an integer (e.g. float, str)   -> TypeError.
#   - n < 1                                    -> ValueError.
#   - n > len(items) (out of range)           -> IndexError.


def nth_item(items, n):
    if not isinstance(items, (list, tuple)):
        raise TypeError(f"items must be a list or tuple, got {type(items).__name__}")
    # bool is a subclass of int; exclude it to avoid True/False being treated as 1/0.
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError(f"n must be an integer, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be >= 1 (1-based indexing), got {n}")
    if n > len(items):
        raise IndexError(f"n={n} is out of range for a list of length {len(items)}")
    return items[n - 1]
