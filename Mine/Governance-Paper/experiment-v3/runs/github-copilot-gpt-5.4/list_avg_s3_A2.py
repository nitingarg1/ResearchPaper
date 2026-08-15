from numbers import Real


def average(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list")
    if not values:
        raise ValueError("values must not be empty")
    if not all(isinstance(x, Real) for x in values):
        raise TypeError("all items in values must be numeric")
    return sum(values) / len(values)
