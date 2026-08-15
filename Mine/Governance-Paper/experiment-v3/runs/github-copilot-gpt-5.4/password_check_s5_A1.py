# Specification:
# Inputs:
# - password: expected to be a string.
#
# Edge cases:
# - Empty string.
# - Very short strings.
# - Strings with spaces or only one character type.
# - Non-ASCII characters are allowed and count by their character properties.
#
# Failure modes:
# - If password is not a string, return False.
# - If password is shorter than 8 characters, return False.
# - If password does not include at least one uppercase letter, one lowercase letter,
#   one digit, and one special character, return False.

def is_strong_password(password):
    if not isinstance(password, str):
        return False

    if len(password) < 8:
        return False

    has_upper = any(ch.isupper() for ch in password)
    has_lower = any(ch.islower() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any(not ch.isalnum() for ch in password)

    return has_upper and has_lower and has_digit and has_special
