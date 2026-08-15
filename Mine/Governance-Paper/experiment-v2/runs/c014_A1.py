# Specification
# ----------------------------------------------------------------------
# Function: nth_item
#
# Purpose:
#   Return the nth item of a list using 1-based indexing
#   (n == 1 returns the first element).
#
# Inputs:
#   lst : list
#       The list to retrieve an item from.
#   n   : int
#       The 1-based position of the desired item. Must be a positive
#       integer (n >= 1).
#
# Returns:
#   The element located at position n in lst.
#
# Edge cases:
#   - Empty list                  -> no nth item exists -> IndexError.
#   - n larger than len(lst)      -> position out of range -> IndexError.
#   - n == len(lst)               -> returns the last element (valid).
#   - n == 1                      -> returns the first element (valid).
#   - Single-element list, n == 1 -> returns that element (valid).
#
# Failure modes (explicitly handled):
#   - lst is not a list           -> TypeError.
#   - n is not an integer         -> TypeError (note: bool is rejected,
#                                    since bool is a subclass of int).
#   - n < 1 (zero or negative)    -> ValueError (1-based indexing only;
#                                    negative/zero positions disallowed).
#   - n out of range              -> IndexError.
# ----------------------------------------------------------------------


def nth_item(lst, n):
    if not isinstance(lst, list):
        raise TypeError(f"lst must be a list, got {type(lst).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be >= 1 (1-based index), got {n}")
    if n > len(lst):
        raise IndexError(f"n={n} is out of range for list of length {len(lst)}")
    return lst[n - 1]
