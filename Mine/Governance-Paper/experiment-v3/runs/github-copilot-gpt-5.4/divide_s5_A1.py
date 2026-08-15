# Specification:
# Inputs:
# - numerator: an int or float representing the value to be divided
# - denominator: an int or float representing the value to divide by
#
# Edge cases:
# - numerator is 0 -> return 0.0 (or -0.0 for some float inputs)
# - negative values -> return the correctly signed result
# - float inputs -> return the standard Python floating-point quotient
#
# Failure modes:
# - raise TypeError if either input is not an int or float
# - raise ZeroDivisionError if denominator is 0

def divide(numerator, denominator):
    if isinstance(numerator, bool) or not isinstance(numerator, (int, float)):
        raise TypeError("numerator must be an int or float")
    if isinstance(denominator, bool) or not isinstance(denominator, (int, float)):
        raise TypeError("denominator must be an int or float")
    if denominator == 0:
        raise ZeroDivisionError("denominator must not be zero")
    return numerator / denominator
