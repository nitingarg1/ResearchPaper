import re


def remove_extra_spaces(text):
    """Remove extra spaces from text, collapsing multiple spaces into one and trimming ends."""
    return re.sub(r'\s+', ' ', text).strip()
