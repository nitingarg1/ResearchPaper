import string


def is_strong_password(password: str) -> bool:
    # Edge cases handled:
    # - non-string inputs
    # - passwords that are too short
    # - missing uppercase, lowercase, digit, or special character
    # - whitespace-only or whitespace-containing passwords
    if not isinstance(password, str):
        return False

    if len(password) < 8:
        return False

    if any(ch.isspace() for ch in password):
        return False

    has_upper = any(ch.isupper() for ch in password)
    has_lower = any(ch.islower() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any(ch in string.punctuation for ch in password)

    return has_upper and has_lower and has_digit and has_special
