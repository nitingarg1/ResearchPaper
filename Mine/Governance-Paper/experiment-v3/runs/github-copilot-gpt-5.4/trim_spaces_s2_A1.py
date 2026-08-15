# Specification
# Inputs:
# - text: a string whose extra whitespace should be collapsed.
#
# Edge cases:
# - Empty string returns an empty string.
# - Strings with leading/trailing spaces are trimmed.
# - Multiple consecutive whitespace characters (spaces, tabs, newlines) are reduced to one space.
# - A string with no extra spaces is returned unchanged in content.
#
# Failure modes:
# - Raises TypeError if text is not a string.

def remove_extra_spaces(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return " ".join(text.split())
