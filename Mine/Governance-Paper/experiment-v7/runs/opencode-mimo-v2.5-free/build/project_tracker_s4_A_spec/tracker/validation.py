from __future__ import annotations

LEGAL_STATUSES = ("todo", "in_progress", "done")

# Legal transitions: from_status -> set of allowed target statuses
LEGAL_TRANSITIONS: dict[str, set[str]] = {
    "todo": {"in_progress"},
    "in_progress": {"todo", "done"},
    "done": {"in_progress"},
}


def validate_non_empty_string(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")


def validate_status(status: str) -> None:
    if status not in LEGAL_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Must be one of: {LEGAL_STATUSES}")


def validate_transition(current: str, target: str) -> None:
    allowed = LEGAL_TRANSITIONS.get(current, set())
    if target not in allowed:
        raise ValueError(
            f"Cannot transition task from '{current}' to '{target}'. "
            f"Allowed transitions from '{current}': {sorted(allowed)}"
        )
