from tracker.exceptions import ValidationError
from tracker.storage import storage

MAX_NAME_LENGTH = 100
MIN_NAME_LENGTH = 1

VALID_NAME_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_- .")


def validate_project_name(name: str) -> str:
    if not isinstance(name, str):
        raise ValidationError("Project name must be a string")
    name = name.strip()
    if not name:
        raise ValidationError("Project name cannot be empty")
    if len(name) < MIN_NAME_LENGTH:
        raise ValidationError(f"Project name must be at least {MIN_NAME_LENGTH} character")
    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(f"Project name must be at most {MAX_NAME_LENGTH} characters")
    if not all(c in VALID_NAME_CHARS for c in name):
        raise ValidationError("Project name can only contain letters, numbers, spaces, hyphens, underscores, and periods")
    return name


def validate_owner(owner_uid: str) -> str:
    if not isinstance(owner_uid, str):
        raise ValidationError("Owner UID must be a string")
    owner_uid = owner_uid.strip()
    if not owner_uid:
        raise ValidationError("Owner UID cannot be empty")
    user = storage.get_user(owner_uid)
    if user is None:
        raise ValidationError(f"User '{owner_uid}' does not exist")
    return owner_uid