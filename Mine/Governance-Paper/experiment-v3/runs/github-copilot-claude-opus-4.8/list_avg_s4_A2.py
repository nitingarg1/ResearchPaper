def average(numbers):
    """Return the arithmetic mean of a list of numbers.

    Edge cases / failure modes considered:
    - Empty list: division by zero -> raise ValueError with a clear message.
    - Non-iterable input: let TypeError propagate naturally, but guard explicitly
      to give a clearer message.
    - Non-numeric elements (str, None, etc.): sum() would raise TypeError;
      validate to surface a precise error.
    - bool is a subclass of int; intentionally allowed (True == 1) but could be
      excluded if undesired.
    - Mixed int/float: handled naturally, returns float.
    - Very large lists / overflow: Python ints are arbitrary precision; floats
      may lose precision but won't overflow easily. Acceptable for general use.
    """
    if not hasattr(numbers, "__iter__"):
        raise TypeError(f"Expected an iterable, got {type(numbers).__name__}")

    items = list(numbers)  # materialize in case of a one-shot iterator

    if len(items) == 0:
        raise ValueError("Cannot compute the average of an empty list")

    total = 0
    for i, x in enumerate(items):
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError(
                f"Element at index {i} is not a number: {x!r} ({type(x).__name__})"
            )
        total += x

    return total / len(items)
