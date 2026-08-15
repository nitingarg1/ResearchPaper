# Specification:
# Inputs:
# - numerator: a number to be divided
# - denominator: a number to divide by
#
# Edge cases:
# - denominator is zero
# - inputs are integers or floats
# - inputs may be negative
#
# Failure modes:
# - raise ZeroDivisionError if denominator is zero
# - raise TypeError if either input is not a number

def divide_numbers(numerator, denominator):
    if not isinstance(numerator, (int, float)) or not isinstance(denominator, (int, float)):
        raise TypeError("Both numerator and denominator must be numbers.")
    if denominator == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return numerator / denominator
