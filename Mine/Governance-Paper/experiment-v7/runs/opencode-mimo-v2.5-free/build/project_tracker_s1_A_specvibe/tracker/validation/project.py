def validate_project_name(name: str) -> None:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Project name must be a non-empty string.")
    if len(name) > 200:
        raise ValueError("Project name must be at most 200 characters.")
