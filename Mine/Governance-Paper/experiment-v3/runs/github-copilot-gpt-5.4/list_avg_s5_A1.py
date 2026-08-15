# Inputs:
# - numbers: a list of numeric values (int or float)
#
# Edge cases:
# - An empty list has no average and should raise ValueError.
# - A single-item list should return that item as a float.
#
# Failure modes:
# - Raise TypeError if numbers is not a list.
# - Raise TypeError if any item in numbers is not numeric.

def average(numbers):
    if not isinstance(numbers, list):
        raise TypeError("numbers must be a list")
    if not numbers:
        raise ValueError("numbers must not be empty")
    if not all(isinstance(x, (int, float)) for x in numbers):
        raise TypeError("all items in numbers must be numeric")
    return sum(numbers) / len(numbers)
