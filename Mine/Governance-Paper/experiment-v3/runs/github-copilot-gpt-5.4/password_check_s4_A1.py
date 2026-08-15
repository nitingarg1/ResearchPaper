# Specification:
# Inputs:
# - password: expected to be a string.
#
# Edge cases:
# - Empty string.
# - Password exactly at the minimum length.
# - Password containing spaces or tabs.
# - Password containing only some required character classes.
# - Non-ASCII characters are allowed, but strength checks are based on Python's
#   built-in character classification methods.
#
# Failure modes:
# - If password is not a string (including None), return False.
# - Return False if the password is too short, contains whitespace, or is missing
#   any required character class.
#
# Strength rules:
# - At least 8 characters long.
# - Contains at least one lowercase letter.
# - Contains at least one uppercase letter.
# - Contains at least one digit.
# - Contains at least one special character (not alphanumeric).
# - Contains no whitespace.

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
