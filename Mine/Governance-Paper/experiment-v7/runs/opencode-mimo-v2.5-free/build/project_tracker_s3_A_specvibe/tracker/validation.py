STATUSES = ("todo", "in_progress", "done")

LEGAL_TRANSITIONS = {
    "todo": {"in_progress"},
    "in_progress": {"todo", "done"},
    "done": set(),
}


def validate_string(value: object, field_name: str) -> None:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a str")
    if not value.strip():
        raise ValueError(f"{field_name} must not be empty or whitespace-only")


def validate_id(value: object, field_name: str) -> None:
    if not isinstance(value, int):
        raise TypeError(f"{field_name} must be an int")


def validate_status(status: str) -> None:
    if status not in STATUSES:
        raise ValueError(
            f"status must be one of {STATUSES}, got {status!r}"
        )


def validate_transition(current: str, target: str) -> None:
    if target not in LEGAL_TRANSITIONS[current]:
        raise ValueError(
            f"Illegal status transition: {current} -> {target}"
        )
