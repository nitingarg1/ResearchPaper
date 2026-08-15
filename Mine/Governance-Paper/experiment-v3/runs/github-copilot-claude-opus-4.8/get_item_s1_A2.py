def nth_item(lst, n):
    """
    Return the nth item (1-indexed) of a list.

    Reasoning about edge cases and failure modes:
    - `lst` may not be a list/sequence -> validate it's indexable.
    - `n` must be an integer; floats like 2.0 or strings should be rejected.
    - 1-indexed means n=1 -> lst[0]; n must be >= 1.
    - n could exceed len(lst) -> out of range.
    - Empty list -> any n is out of range.
    - Negative or zero n -> invalid for 1-indexed access.
    - bool is a subclass of int in Python; reject True/False to avoid surprises.
    """
    if not isinstance(lst, (list, tuple)):
        raise TypeError(f"Expected a list or tuple, got {type(lst).__name__}")

    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Index n must be an integer, got {type(n).__name__}")

    if n < 1:
        raise ValueError(f"Index n must be >= 1 (1-indexed), got {n}")

    if n > len(lst):
        raise IndexError(
            f"Index n={n} is out of range for a sequence of length {len(lst)}"
        )

    return lst[n - 1]
