from tracker.errors import InvalidArgument, InvalidTransition

VALID_STATUSES = {"todo", "in_progress", "done"}

LEGAL_TRANSITIONS = {
    "todo": {"in_progress", "done"},
    "in_progress": {"done", "todo"},
    "done": set(),
}


def validate_str(value, field_name: str) -> str:
    if not isinstance(value, str):
        raise InvalidArgument(f"{field_name} must be a str")
    stripped = value.strip()
    if not stripped:
        raise InvalidArgument(f"{field_name} must be non-empty after stripping whitespace")
    return stripped


def validate_int(value, field_name: str) -> int:
    if not isinstance(value, int):
        raise InvalidArgument(f"{field_name} must be an int")
    return value


def validate_status(status: str) -> str:
    validate_str(status, "status")
    if status not in VALID_STATUSES:
        raise InvalidArgument(f"status must be one of {sorted(VALID_STATUSES)}")
    return status


def validate_transition(current: str, target: str) -> None:
    if target not in LEGAL_TRANSITIONS[current]:
        raise InvalidTransition(
            f"Cannot transition from '{current}' to '{target}'"
        )
