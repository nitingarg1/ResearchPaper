def validate_non_empty_string(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} must be non-empty")
    return stripped


def validate_id(value, entity_name: str) -> int:
    if not isinstance(value, int):
        raise ValueError(f"{entity_name} ID must be an integer")
    return value
