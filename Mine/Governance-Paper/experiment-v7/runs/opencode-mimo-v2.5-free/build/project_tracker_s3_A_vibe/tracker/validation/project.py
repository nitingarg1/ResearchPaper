def validate_project_name(name):
    if not name or not isinstance(name, str) or not name.strip():
        raise ValueError("Project name must be a non-empty string")
    return name.strip()
