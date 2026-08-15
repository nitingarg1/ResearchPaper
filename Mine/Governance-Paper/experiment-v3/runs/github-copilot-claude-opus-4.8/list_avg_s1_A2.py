def average(numbers):
    """Return the arithmetic mean of a list of numbers.

    Edge cases / failure modes considered:
    - Empty list: no mean is defined -> raise ValueError rather than
      cause a ZeroDivisionError with an opaque message.
    - Non-iterable input (e.g. None, int): let it fail, but give a
      clear TypeError by validating it is a sequence-like iterable.
    - Non-numeric elements (e.g. strings): sum() would raise TypeError;
      we surface a clearer message identifying the offending value.
    - bool is a subclass of int; treated as numbers (True==1, False==0),
      which is standard Python behavior.
    - Very large lists / overflow: Python ints are arbitrary precision;
      floats may lose precision but won't overflow to inf for typical input.
    - NaN elements: mean will be NaN (propagates), which is mathematically
      correct; not treated as an error.
    """
    try:
        n = len(numbers)
    except TypeError:
        raise TypeError(f"average() expected a sized iterable, got {type(numbers).__name__}")

    if n == 0:
        raise ValueError("average() arg is an empty sequence")

    total = 0
    for i, x in enumerate(numbers):
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            if not isinstance(x, (int, float)):
                raise TypeError(f"average() element at index {i} is not a number: {x!r}")
        total += x

    return total / n
