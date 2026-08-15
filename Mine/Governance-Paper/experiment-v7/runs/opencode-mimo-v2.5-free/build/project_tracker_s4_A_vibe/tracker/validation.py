from .models import Status, VALID_TRANSITIONS


def validate_name(name: str, entity: str = "entity") -> None:
    if not name or not name.strip():
        raise ValueError(f"{entity} name cannot be empty")


def validate_status_transition(current: Status, new: Status) -> None:
    if new not in VALID_TRANSITIONS[current]:
        raise ValueError(
            f"Invalid status transition: {current.value} -> {new.value}"
        )


def parse_status(status_str: str) -> Status:
    try:
        return Status(status_str)
    except ValueError:
        raise ValueError(
            f"Invalid status '{status_str}'. Must be one of: todo, in_progress, done"
        )
