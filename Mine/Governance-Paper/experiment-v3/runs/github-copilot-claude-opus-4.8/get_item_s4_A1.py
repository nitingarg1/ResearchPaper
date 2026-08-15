# Specification
# ------------------------------------------------------------------
# Function: get_nth_item
# Purpose : Return the nth item of a list.
#
# Inputs:
#   - items: a list (or any sequence supporting len() and integer
#            indexing) from which to retrieve an element.
#   - n:     an integer index identifying which item to return.
#            Interpreted as 1-based by default (n=1 -> first item),
#            controlled by the `one_based` flag.
#   - one_based: bool. If True (default), n counts from 1.
#                If False, n counts from 0 (standard Python indexing).
#
# Edge cases:
#   - Empty list: any n is out of range -> IndexError.
#   - n refers to the first or last valid element (boundaries).
#   - Negative n: with one_based=True, negative values are rejected;
#                 with one_based=False, negative values follow Python's
#                 from-the-end semantics (n=-1 -> last item).
#   - n equal to len(items) (one_based) or len(items)-1 (zero_based)
#     is the last valid index; one past that is out of range.
#
# Failure modes:
#   - items is not a list           -> TypeError.
#   - n is not an integer (e.g. float, str, bool) -> TypeError.
#     (bool is explicitly rejected since it is an int subclass.)
#   - n is out of the valid range   -> IndexError.
# ------------------------------------------------------------------


def get_nth_item(items, n, one_based=True):
    if not isinstance(items, list):
        raise TypeError(f"items must be a list, got {type(items).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n must be an integer, got {type(n).__name__}")

    if one_based:
        if n < 1:
            raise IndexError(f"n must be >= 1 when one_based=True, got {n}")
        index = n - 1
    else:
        index = n

    length = len(items)
    if index < -length or index >= length:
        raise IndexError(
            f"index out of range: n={n} (one_based={one_based}) "
            f"for list of length {length}"
        )

    return items[index]
