# Specification:
# Inputs:
# - text: a string that may contain zero or more spaces.
#
# Edge cases:
# - Empty string returns an empty string.
# - Leading and trailing spaces are removed.
# - Multiple consecutive internal spaces are collapsed to a single space.
# - Strings with no extra spaces are returned unchanged.
#
# Failure modes:
# - Raises TypeError if text is not a string.

def remove_extra_spaces(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return " ".join(text.split())
