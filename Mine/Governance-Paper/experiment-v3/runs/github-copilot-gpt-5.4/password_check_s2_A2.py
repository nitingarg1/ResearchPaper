def is_strong_password(password: str) -> bool:
    # Edge cases handled:
    # - Non-string or empty input -> False
    # - Too short -> False
    # - Missing any required character class -> False
    # - Whitespace inside password -> False

    if not isinstance(password, str):
        return False

    if len(password) < 8 or any(ch.isspace() for ch in password):
        return False

    has_lower = any(ch.islower() for ch in password)
    has_upper = any(ch.isupper() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any(not ch.isalnum() for ch in password)

    return has_lower and has_upper and has_digit and has_special
