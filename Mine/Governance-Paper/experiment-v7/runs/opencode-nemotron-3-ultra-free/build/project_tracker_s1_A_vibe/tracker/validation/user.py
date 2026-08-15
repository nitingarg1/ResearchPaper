from tracker.exceptions import ValidationError

MAX_NAME_LENGTH = 50
MIN_NAME_LENGTH = 1

VALID_NAME_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_- ")


def validate_user_name(name: str) -> str:
    if not isinstance(name, str):
        raise ValidationError("User name must be a string")
    name = name.strip()
    if not name:
        raise ValidationError("User name cannot be empty")
    if len(name) < MIN_NAME_LENGTH:
        raise ValidationError(f"User name must be at least {MIN_NAME_LENGTH} character")
    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(f"User name must be at most {MAX_NAME_LENGTH} characters")
    if not all(c in VALID_NAME_CHARS for c in name):
        raise ValidationError("User name can only contain letters, numbers, spaces, hyphens, and underscores")
    return name