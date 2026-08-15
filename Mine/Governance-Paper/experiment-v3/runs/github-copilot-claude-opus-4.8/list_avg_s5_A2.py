def average(numbers):
    """Return the arithmetic mean of a list of numbers.

    Edge cases / failure modes considered:
    - Empty list -> can't divide by zero. Raise ValueError (mean is undefined).
    - Non-iterable input (e.g., None, int) -> raise TypeError with clear message.
    - Non-numeric elements (str, None, etc.) -> sum() would raise TypeError;
      validate and raise a clear TypeError instead.
    - bool is a subclass of int; usually unintended in a numeric average,
      so reject it to avoid silent True/False -> 1/0 surprises.
    - Generators/iterators -> materialize to a list so we can check length
      and iterate safely without exhausting the input.
    - Large lists / float precision -> use math.fsum for accurate summation.
    - NaN/inf -> allowed to propagate (valid floats); caller's responsibility.
    """
    import math
    from numbers import Real

    try:
        items = list(numbers)
    except TypeError:
        raise TypeError(f"average() expected an iterable, got {type(numbers).__name__}")

    if not items:
        raise ValueError("average() arg is an empty sequence")

    for x in items:
        if isinstance(x, bool) or not isinstance(x, Real):
            raise TypeError(f"average() requires numeric elements, got {type(x).__name__}")

    return math.fsum(items) / len(items)
