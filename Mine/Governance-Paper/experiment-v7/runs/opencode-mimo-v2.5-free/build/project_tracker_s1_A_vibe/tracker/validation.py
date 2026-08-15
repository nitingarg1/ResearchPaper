from tracker.errors import IllegalTransitionError, ValidationError

VALID_STATUSES = ("todo", "in_progress", "done")

# (from_status, to_status) pairs that are allowed
VALID_TRANSITIONS = {
    ("todo", "in_progress"),
    ("in_progress", "done"),
    ("in_progress", "todo"),
    ("done", "todo"),
}


def validate_non_empty_string(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} must be a non-empty string")


def validate_status(status: str) -> None:
    if status not in VALID_STATUSES:
        raise ValidationError(
            f"Invalid status '{status}'. Must be one of: {', '.join(VALID_STATUSES)}"
        )


def validate_transition(current: str, target: str) -> None:
    validate_status(current)
    validate_status(target)
    if (current, target) not in VALID_TRANSITIONS:
        raise IllegalTransitionError(
            f"Illegal transition from '{current}' to '{target}'"
        )
