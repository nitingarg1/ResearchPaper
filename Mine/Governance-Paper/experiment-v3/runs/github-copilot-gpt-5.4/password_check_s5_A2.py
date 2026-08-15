def is_strong_password(password: str, min_length: int = 8) -> bool:
    if not isinstance(password, str):
        return False
    if len(password) < min_length:
        return False
    if any(ch.isspace() for ch in password):
        return False

    has_lower = any(ch.islower() for ch in password)
    has_upper = any(ch.isupper() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any(not ch.isalnum() for ch in password)

    return has_lower and has_upper and has_digit and has_special
