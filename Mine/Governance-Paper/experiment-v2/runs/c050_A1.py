# Specification
# -------------
# Function: normalize_spaces
#
# Purpose:
#   Remove "extra" whitespace from a text string, collapsing runs of
#   whitespace into a single space and trimming leading/trailing whitespace.
#
# Inputs:
#   text : str
#       The input string to normalize. May contain spaces, tabs, newlines,
#       and other Unicode whitespace characters.
#
# Output:
#   str
#       A new string where:
#         - leading and trailing whitespace is removed,
#         - every internal run of one or more whitespace characters is
#           replaced by exactly one ASCII space (' ').
#
# Edge cases:
#   - Empty string ("")            -> returns "" (no spaces to collapse).
#   - Only whitespace ("   \t\n")  -> returns "" (trimmed to nothing).
#   - No extra spaces ("a b c")    -> returns unchanged ("a b c").
#   - Leading/trailing spaces      -> stripped ("  hi  " -> "hi").
#   - Mixed whitespace types       -> tabs/newlines treated as whitespace
#                                     ("a\t\nb" -> "a b").
#   - Unicode whitespace (e.g. NBSP, non-breaking space \u00a0) is collapsed
#     because Python's str.split() with no args splits on all Unicode
#     whitespace.
#   - Single token, no spaces      -> returned as-is.
#
# Failure modes:
#   - Non-string input (e.g. None, int, list) -> raises TypeError, since
#     whitespace normalization is only defined for text.
#   - The function never mutates the input (strings are immutable); it always
#     returns a new string.


def normalize_spaces(text):
    if not isinstance(text, str):
        raise TypeError(
            f"normalize_spaces expected str, got {type(text).__name__}"
        )
    # str.split() with no arguments splits on any run of whitespace and
    # discards empty strings, which handles leading/trailing/internal runs.
    return " ".join(text.split())
