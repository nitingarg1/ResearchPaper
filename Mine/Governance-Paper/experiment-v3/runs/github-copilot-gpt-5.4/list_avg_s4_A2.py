from numbers import Real

def average(values):
    # Handle failure modes up front: empty input, non-numeric items, and bools.
    if not values:
        raise ValueError("values must not be empty")

    total = 0
    count = 0

    for value in values:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError("all values must be real numbers")
        total += value
        count += 1

    return total / count
