# Specification:
# Inputs:
# - password: expected to be a string containing the candidate password.
#
# Edge cases:
# - None, empty string, or non-string input.
# - Passwords exactly at the minimum length.
# - Passwords containing whitespace.
# - Passwords using only one character category.
#
# Failure modes:
# - Return False for invalid input types.
# - Return False if the password is too short or missing required character types.
# - Return False if the password contains whitespace.

def is_strong_password(password):
    if not isinstance(password, str):
        return False

    if len(password) < 8:
        return False

    if any(ch.isspace() for ch in password):
        return False

    has_lower = any(ch.islower() for ch in password)
    has_upper = any(ch.isupper() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any(not ch.isalnum() for ch in password)

    return has_lower and has_upper and has_digit and has_special
