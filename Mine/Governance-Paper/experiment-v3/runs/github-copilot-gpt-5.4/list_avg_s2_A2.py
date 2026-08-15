from math import fsum
from numbers import Real


def average(values):
    # Edge cases handled:
    # - empty list -> ValueError
    # - non-list input -> TypeError
    # - non-numeric items -> TypeError
    if not isinstance(values, list):
        raise TypeError("values must be a list")
    if not values:
        raise ValueError("values must not be empty")
    if not all(isinstance(x, Real) for x in values):
        raise TypeError("all items in values must be numeric")

    return fsum(values) / len(values)
