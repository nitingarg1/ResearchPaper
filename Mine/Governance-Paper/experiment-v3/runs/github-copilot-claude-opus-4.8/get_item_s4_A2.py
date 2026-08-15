def nth_item(lst, n):
    """Return the nth item (1-indexed) of a list.

    Edge cases and failure modes considered:
    - lst is not a list/sequence -> raise TypeError.
    - n is not an integer (e.g., float, str, bool) -> raise TypeError.
      (bool is a subclass of int, so reject it explicitly to avoid True==1 surprises.)
    - n < 1 -> invalid for 1-indexed access -> raise ValueError.
    - n > len(lst) -> out of range -> raise IndexError.
    - empty list -> any n is out of range -> IndexError.
    - Avoid negative-index wraparound (n=-1 shouldn't grab the last item silently);
      handled by the n < 1 check.
    """
    if not isinstance(lst, (list, tuple)):
        raise TypeError(f"Expected a list or tuple, got {type(lst).__name__}")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Index n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"Index n must be >= 1 (1-indexed), got {n}")
    if n > len(lst):
        raise IndexError(f"Index n={n} out of range for length {len(lst)}")
    return lst[n - 1]
