def average(values):
    """Return the arithmetic mean of a list of numbers.

    Edge cases / failure modes considered:
    - Empty list: mean is undefined (0/0). Raising ValueError is clearer
      than returning 0, which would silently hide a likely bug.
    - Non-iterable input (e.g. None, int): let it fail loudly via TypeError
      when iterated; we validate explicitly for a clearer message.
    - Non-numeric elements (str, None, etc.): sum() will raise TypeError;
      we surface a clearer message identifying the bad element.
    - Booleans: technically ints in Python (True==1); allowed by design.
    - Mixed int/float: fine, Python promotes to float as needed.
    - Large lists / overflow: Python ints are arbitrary precision; floats
      may overflow to inf, which is the language's documented behavior.
    - Generators / one-shot iterables: materialize to a list so length and
      sum both work without exhausting the iterator twice.
    - NaN elements: propagate naturally (result becomes NaN); not special-cased.
    """
    if values is None:
        raise TypeError("average() argument must be an iterable of numbers, not None")

    items = list(values)  # materialize to support generators and get a length

    n = len(items)
    if n == 0:
        raise ValueError("average() arg is an empty sequence")

    total = 0
    for i, x in enumerate(items):
        if isinstance(x, bool):
            x = int(x)
        elif not isinstance(x, (int, float)):
            raise TypeError(
                f"average() element at index {i} is not a number: {x!r}"
            )
        total += x

    return total / n
