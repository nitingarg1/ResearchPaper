import string


def is_strong_password(password: str) -> bool:
    # Failure modes considered:
    # - Non-string input
    # - Too short to be meaningfully strong
    # - Missing one or more character classes
    # - Embedded whitespace, which is often accidental in user input
    if not isinstance(password, str):
        return False

    if len(password) < 8:
        return False

    if any(ch.isspace() for ch in password):
        return False

    has_lower = any(ch.islower() for ch in password)
    has_upper = any(ch.isupper() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any(ch in string.punctuation for ch in password)

    return has_lower and has_upper and has_digit and has_special
