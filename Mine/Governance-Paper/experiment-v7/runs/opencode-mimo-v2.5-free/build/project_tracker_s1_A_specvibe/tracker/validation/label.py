def validate_label_name(name: str) -> None:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Label name must be a non-empty string.")
    if len(name) > 50:
        raise ValueError("Label name must be at most 50 characters.")
