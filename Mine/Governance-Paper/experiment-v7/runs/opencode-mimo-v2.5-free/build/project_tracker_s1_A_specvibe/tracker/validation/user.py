def validate_user_name(name: str) -> None:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("User name must be a non-empty string.")
    if len(name) > 100:
        raise ValueError("User name must be at most 100 characters.")
