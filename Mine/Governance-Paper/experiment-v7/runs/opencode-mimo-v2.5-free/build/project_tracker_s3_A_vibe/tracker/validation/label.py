def validate_label_name(name):
    if not name or not isinstance(name, str) or not name.strip():
        raise ValueError("Label name must be a non-empty string")
    return name.strip()
