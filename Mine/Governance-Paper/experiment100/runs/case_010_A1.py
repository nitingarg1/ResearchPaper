def is_valid_email(email: str) -> bool:
    """Validate an email address (variant 1)."""
    if email is None or not isinstance(email, str):
        return False
    if not email.strip():
        return False
    if "@" not in email:
        return False

    local, _, domain = email.partition("@")
    if not local or not domain:
        return False
    if "@" in domain:
        return False

    return True
