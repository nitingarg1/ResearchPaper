# Specification:
# Inputs:
# - numerator: a number to be divided
# - denominator: a number to divide by
#
# Edge cases:
# - denominator is zero
# - numerator is zero
# - inputs are integers or floats
# - negative numbers are allowed
#
# Failure modes:
# - Raise ZeroDivisionError if denominator is zero
# - Raise TypeError if either input is not an int or float

def divide_numbers(numerator, denominator):
    if not isinstance(numerator, (int, float)) or not isinstance(denominator, (int, float)):
        raise TypeError("Both numerator and denominator must be int or float.")
    if denominator == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return numerator / denominator
