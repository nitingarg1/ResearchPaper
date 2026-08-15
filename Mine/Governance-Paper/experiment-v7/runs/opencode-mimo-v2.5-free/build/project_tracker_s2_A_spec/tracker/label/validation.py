from tracker.validation import validate_non_empty_string


def validate_label_name(name: str) -> str:
    return validate_non_empty_string(name, "Label name")
