from numbers import Real

def average(values):
    # Edge cases handled:
    # - empty list: raise ValueError to avoid division by zero
    # - non-list input: raise TypeError
    # - non-numeric items (and bools): raise TypeError
    if not isinstance(values, list):
        raise TypeError("values must be a list")

    if not values:
        raise ValueError("values must not be empty")

    total = 0.0
    for item in values:
        if isinstance(item, bool) or not isinstance(item, Real):
            raise TypeError("all items must be numeric")
        total += item

    return total / len(values)
