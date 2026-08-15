_VALID_STATUSES = {"todo", "in_progress", "done"}


def _validate_non_empty_string(value: str, field_name: str) -> None:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a str")
    if not value.strip():
        raise ValueError(f"{field_name} must be non-empty and non-whitespace-only")


def validate_name(value: str, entity: str) -> None:
    _validate_non_empty_string(value, f"{entity} name")


def validate_text(value: str) -> None:
    _validate_non_empty_string(value, "text")


def validate_status(status: str) -> None:
    if not isinstance(status, str):
        raise TypeError("status must be a str")
    if status not in _VALID_STATUSES:
        raise ValueError(
            f"Invalid status '{status}'; must be one of: {', '.join(sorted(_VALID_STATUSES))}"
        )
