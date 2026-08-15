from numbers import Real


def average(values):
    # Handle failure modes explicitly:
    # - empty input: no average exists
    # - non-numeric items: reject clearly
    # - bools: exclude even though bool is a Real subclass
    if not values:
        raise ValueError("average() requires at least one value")

    total = 0.0
    count = 0

    for value in values:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError("average() requires only numeric values")
        total += value
        count += 1

    return total / count
