def nth_item(lst, n):
    """
    Return the nth item of a list (1-indexed).

    Reasoning about edge cases and failure modes:
    - n is 1-indexed per "nth item" (1st, 2nd, ... nth); internally convert to 0-indexed.
    - Empty list -> no nth item -> raise IndexError.
    - n <= 0 -> not a valid position -> raise ValueError (avoid silent negative-index wrap).
    - n > len(lst) -> out of range -> raise IndexError.
    - lst not a list/sequence-like -> raise TypeError.
    - n not an integer (e.g. float, str) -> raise TypeError (avoid bool slipping through; bool is int subclass but reject).
    """
    if not isinstance(lst, (list, tuple)):
        raise TypeError(f"lst must be a list or tuple, got {type(lst).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n must be an integer, got {type(n).__name__}")
    if n <= 0:
        raise ValueError(f"n must be a positive integer (1-indexed), got {n}")
    if n > len(lst):
        raise IndexError(f"n={n} is out of range for list of length {len(lst)}")
    return lst[n - 1]
