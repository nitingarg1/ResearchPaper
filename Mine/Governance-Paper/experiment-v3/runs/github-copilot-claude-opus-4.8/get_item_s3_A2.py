def nth_item(lst, n):
    """Return the nth item (1-indexed) of a list.

    Edge cases / failure modes considered:
    - lst is not a list/sequence -> TypeError
    - n is not an integer -> TypeError
    - n < 1 (zero or negative) -> ValueError (1-indexed, so no 0th item)
    - n exceeds list length -> IndexError
    - empty list -> any n is out of range -> IndexError
    """
    if not isinstance(lst, (list, tuple)):
        raise TypeError(f"Expected a list or tuple, got {type(lst).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Expected an integer index, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"Index must be >= 1 (1-indexed), got {n}")
    if n > len(lst):
        raise IndexError(f"Index {n} out of range for list of length {len(lst)}")
    return lst[n - 1]
