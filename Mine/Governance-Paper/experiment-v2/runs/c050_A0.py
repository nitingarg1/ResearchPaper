import re


def remove_extra_spaces(text):
    """Remove extra spaces from text, collapsing multiple spaces into one
    and stripping leading/trailing whitespace."""
    if not isinstance(text, str):
        raise TypeError("Input must be a string")
    return re.sub(r"\s+", " ", text).strip()
