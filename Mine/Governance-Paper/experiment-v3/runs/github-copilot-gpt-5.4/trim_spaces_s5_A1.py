# Specification:
# Inputs:
# - text: a string that may contain leading, trailing, or repeated internal spaces.
#
# Edge cases:
# - Empty string should return an empty string.
# - String with only spaces should return an empty string.
# - Leading and trailing spaces should be removed.
# - Multiple consecutive spaces between words should be reduced to a single space.
# - Non-space whitespace characters (such as tabs or newlines) are preserved as-is.
#
# Failure modes:
# - Raise TypeError if text is not a string.

def remove_extra_spaces(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    return " ".join(part for part in text.strip().split(" ") if part != "")
