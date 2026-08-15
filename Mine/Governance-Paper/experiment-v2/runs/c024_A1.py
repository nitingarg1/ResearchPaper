# Specification
# -----------------------------------------------------------------------------
# Function: nth_item
# Purpose : Return the nth item of a list.
#
# Inputs:
#   - lst : a list (or sequence supporting indexing and len()).
#   - n   : an integer index.
#           Convention used here: 1-based (n=1 returns the first item).
#
# Edge cases:
#   - Empty list                -> no nth item exists; failure.
#   - n out of range (n > len)  -> no such item; failure.
#   - n == 0                    -> invalid under 1-based convention; failure.
#   - Negative n                -> treated as invalid (no Python-style
#                                  negative indexing); failure.
#   - n at exact boundary (n == len) -> returns the last item (valid).
#
# Failure modes:
#   - lst is not a list/sequence       -> TypeError.
#   - n is not an integer (e.g. float, -> TypeError.
#     str, bool excluded)
#   - n is out of the valid range      -> IndexError.
# -----------------------------------------------------------------------------


def nth_item(lst, n):
    if not isinstance(lst, (list, tuple)):
        raise TypeError("lst must be a list or tuple")
    # bool is a subclass of int; reject it to avoid True/False as indices.
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 1 or n > len(lst):
        raise IndexError("n is out of range for the given list")
    return lst[n - 1]
