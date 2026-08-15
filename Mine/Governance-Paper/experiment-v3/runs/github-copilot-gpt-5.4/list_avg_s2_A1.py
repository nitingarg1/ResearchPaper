# Inputs:
# - values: a list (or other iterable) of numeric values.
#
# Edge cases:
# - Empty input: raise ValueError because an average is undefined.
# - Single value: return that value as a float.
#
# Failure modes:
# - Non-iterable input: raises TypeError.
# - Any non-numeric element: raises TypeError.
def average(values):
    values = list(values)
    if not values:
        raise ValueError("average is undefined for an empty list")

    total = 0.0
    for value in values:
        if not isinstance(value, (int, float)):
            raise TypeError("all items must be numeric")
        total += value

    return total / len(values)
