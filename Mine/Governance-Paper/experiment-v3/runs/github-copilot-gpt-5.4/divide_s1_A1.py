# Specification:
# Inputs:
# - numerator: a number to be divided
# - denominator: a number to divide by
#
# Edge cases:
# - denominator is zero
# - numerator or denominator is not an int or float
# - negative numbers
# - floating-point inputs
#
# Failure modes:
# - Raise TypeError if either input is not numeric
# - Raise ZeroDivisionError if denominator is zero

def divide(numerator, denominator):
    if not isinstance(numerator, (int, float)) or not isinstance(denominator, (int, float)):
        raise TypeError("Both numerator and denominator must be numeric.")
    if denominator == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return numerator / denominator
