from tracker.validation import validate_non_empty_string


def validate_project_name(name: str) -> str:
    return validate_non_empty_string(name, "Project name")
