# Specification
# ------------
# Function: normalize_spaces(text)
#
# Purpose:
#   Remove "extra" spaces from a text string so that words are separated by
#   exactly one space, with no leading or trailing whitespace.
#
# Inputs:
#   - text: a string (str). The text to be normalized.
#
# Behavior:
#   - Collapses any run of consecutive whitespace into a single ASCII space.
#   - Strips leading and trailing whitespace.
#   - Treats all whitespace characters (spaces, tabs, newlines, carriage
#     returns, form feeds, vertical tabs) as separators by default.
#
# Edge cases:
#   - Empty string ("")            -> returns "".
#   - String of only whitespace    -> returns "".
#   - Leading/trailing spaces       -> stripped.
#   - Multiple spaces between words -> collapsed to one.
#   - Tabs/newlines mixed in        -> treated as whitespace, collapsed to one space.
#   - Single word, no spaces        -> returned unchanged.
#   - Unicode whitespace (e.g. non-breaking space) -> handled by str.split()
#     since Python's default split treats Unicode whitespace as separators.
#
# Failure modes:
#   - Non-string input (e.g. None, int, list, bytes) -> raises TypeError,
#     because string operations are not defined for those types and silently
#     coercing would hide bugs.
#
# Returns:
#   - A new string with normalized spacing. The original input is not mutated
#     (strings are immutable in Python).

def normalize_spaces(text):
    if not isinstance(text, str):
        raise TypeError(
            f"normalize_spaces expected a str, got {type(text).__name__}"
        )
    # str.split() with no args splits on any run of whitespace and discards
    # leading/trailing whitespace; join with a single space rebuilds the text.
    return " ".join(text.split())
