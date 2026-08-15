# Inputs:
# - values: a list of numbers (int or float)
#
# Edge cases:
# - An empty list has no average
# - A list with one number returns that number
# - Mixed ints and floats are allowed
#
# Failure modes:
# - Raise TypeError if values is not a list
# - Raise TypeError if any element is not a number
# - Raise ValueError if the list is empty

def average(values):
    if not isinstance(values, list):
        raise TypeError("values must be a list")
    if not values:
        raise ValueError("values must not be empty")
    if not all(isinstance(x, (int, float)) for x in values):
        raise TypeError("all elements must be numbers")
    return sum(values) / len(values)
