# Specification:
# Inputs:
# - numerator: a number (int or float) to be divided
# - denominator: a number (int or float) to divide by
#
# Edge cases:
# - denominator is 0
# - numerator is 0
# - negative values
# - floating-point values
#
# Failure modes:
# - Raise ZeroDivisionError if denominator is 0
# - Raise TypeError if either input is not an int or float

def divide(numerator, denominator):
    if not isinstance(numerator, (int, float)) or not isinstance(denominator, (int, float)):
        raise TypeError("Both numerator and denominator must be int or float.")
    if denominator == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return numerator / denominator
