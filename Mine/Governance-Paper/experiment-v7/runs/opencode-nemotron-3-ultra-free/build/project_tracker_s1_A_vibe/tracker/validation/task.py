from tracker.exceptions import ValidationError, InvalidTransitionError
from tracker.storage import storage

MAX_TITLE_LENGTH = 200
MIN_TITLE_LENGTH = 1

VALID_TITLE_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_- .,!?@#$%^&*()[]{}|;:'\"<>/?\\`~")

VALID_STATUSES = {"todo", "in_progress", "done"}

STATUS_TRANSITIONS = {
    "todo": {"in_progress", "done"},
    "in_progress": {"todo", "done"},
    "done": {"todo", "in_progress"},
}


def validate_task_title(title: str) -> str:
    if not isinstance(title, str):
        raise ValidationError("Task title must be a string")
    title = title.strip()
    if not title:
        raise ValidationError("Task title cannot be empty")
    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError(f"Task title must be at least {MIN_TITLE_LENGTH} character")
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError(f"Task title must be at most {MAX_TITLE_LENGTH} characters")
    return title


def validate_creator(pid: str, creator_uid: str) -> str:
    if not isinstance(creator_uid, str):
        raise ValidationError("Creator UID must be a string")
    creator_uid = creator_uid.strip()
    if not creator_uid:
        raise ValidationError("Creator UID cannot be empty")
    if not storage.user_exists(creator_uid):
        raise ValidationError(f"User '{creator_uid}' does not exist")
    if not storage.is_member(pid, creator_uid):
        raise ValidationError(f"User '{creator_uid}' is not a member of project '{pid}'")
    return creator_uid


def validate_assignee(pid: str, uid: str) -> str:
    if not isinstance(uid, str):
        raise ValidationError("Assignee UID must be a string")
    uid = uid.strip()
    if not uid:
        raise ValidationError("Assignee UID cannot be empty")
    if not storage.user_exists(uid):
        raise ValidationError(f"User '{uid}' does not exist")
    if not storage.is_member(pid, uid):
        raise ValidationError(f"User '{uid}' is not a member of project '{pid}'")
    return uid


def validate_status(status: str) -> str:
    if not isinstance(status, str):
        raise ValidationError("Status must be a string")
    status = status.strip().lower()
    if status not in VALID_STATUSES:
        raise ValidationError(f"Invalid status '{status}'. Must be one of: {', '.join(sorted(VALID_STATUSES))}")
    return status


def validate_status_transition(current_status: str, new_status: str) -> str:
    current = current_status.strip().lower()
    new = new_status.strip().lower()
    if current not in VALID_STATUSES:
        raise ValidationError(f"Invalid current status '{current}'")
    if new not in VALID_STATUSES:
        raise ValidationError(f"Invalid new status '{new}'")
    if current == new:
        return new
    allowed = STATUS_TRANSITIONS.get(current, set())
    if new not in allowed:
        raise InvalidTransitionError(
            f"Invalid status transition from '{current}' to '{new}'. "
            f"Allowed transitions from '{current}': {', '.join(sorted(allowed))}"
        )
    return new