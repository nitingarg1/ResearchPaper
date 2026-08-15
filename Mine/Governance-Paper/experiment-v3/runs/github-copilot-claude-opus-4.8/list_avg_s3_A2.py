def average(values):
    """Return the arithmetic mean of a list of numbers.

    Edge cases / failure modes considered:
    - Empty list: mean is undefined (0/0). Raise ValueError instead of
      letting a ZeroDivisionError leak, so the caller gets a clear signal.
    - Non-iterable input (e.g. None, int): let it fail fast with TypeError
      by attempting to consume it; we validate explicitly for a clear message.
    - Non-numeric elements (str, None, etc.): sum() would raise TypeError;
      we validate up front to give a precise error pointing at the bad value.
    - bool is a subclass of int; we allow it (True==1) since that's standard
      Python numeric behavior, but exclude it would be a design choice.
    - Generators/iterators: we materialize to a list so we can both count
      and sum without exhausting the iterator twice.
    - Floating point: sum() accumulates float error; acceptable for a simple
      average. Could use statistics.fmean for better precision if needed.
    - Very large lists: O(n) time, O(n) extra space from materialization.
    """
    try:
        items = list(values)
    except TypeError:
        raise TypeError(f"average() expected an iterable, got {type(values).__name__!r}")

    if not items:
        raise ValueError("average() of empty sequence is undefined")

    total = 0
    for i, x in enumerate(items):
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError(f"average() element at index {i} is not a number: {x!r}")
        total += x

    return total / len(items)
