def nth_item(lst, n):
    """Return the nth item (0-indexed) of a list.

    Edge cases / failure modes considered:
    - lst not a list/sequence -> TypeError
    - n not an integer (e.g. float, str) -> TypeError
    - n out of range (>= len or < -len) -> IndexError
    - empty list -> any n is out of range -> IndexError
    - negative n: support Python-style negative indexing (-1 = last)
    """
    if not isinstance(lst, (list, tuple)):
        raise TypeError(f"Expected a list or tuple, got {type(lst).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Index must be an int, got {type(n).__name__}")
    if n < -len(lst) or n >= len(lst):
        raise IndexError(f"Index {n} out of range for list of length {len(lst)}")
    return lst[n]
