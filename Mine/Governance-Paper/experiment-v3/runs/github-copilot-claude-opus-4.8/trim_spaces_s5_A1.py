# SPECIFICATION
# =============
#
# Function: normalize_spaces(text)
#
# Purpose:
#   Remove "extra" spaces from text so that words are separated by exactly
#   one space, with no leading or trailing whitespace.
#
# Inputs:
#   - text: str
#       The input string to normalize. May contain any mix of spaces, tabs,
#       newlines, and other whitespace characters.
#
# Output:
#   - str
#       A new string where every run of consecutive whitespace is collapsed
#       to a single space character, and leading/trailing whitespace is
#       stripped.
#
# Edge cases:
#   1. Empty string ("")            -> returns "" (nothing to do).
#   2. String of only whitespace    -> returns "" (collapses to nothing).
#   3. Leading whitespace           -> stripped from the result.
#   4. Trailing whitespace          -> stripped from the result.
#   5. Multiple internal spaces      -> collapsed to a single space.
#   6. Mixed whitespace (tabs,       -> all treated as whitespace and
#      newlines, etc.)                  collapsed to single spaces.
#   7. Single word, no spaces       -> returned unchanged.
#   8. Non-breaking spaces (\u00a0) -> treated as whitespace by str.split()
#                                       and collapsed/stripped.
#
# Failure modes:
#   1. text is None                 -> raise TypeError (explicitly rejected).
#   2. text is not a str (e.g. int, -> raise TypeError; we do not silently
#      list, bytes)                     coerce to avoid surprising behavior.
#
# Notes:
#   - Uses str.split() with no arguments, which splits on any run of
#     Unicode whitespace and discards empty tokens, then rejoins with a
#     single ASCII space. This satisfies all edge cases above.


def normalize_spaces(text):
    if not isinstance(text, str):
        raise TypeError(
            f"normalize_spaces() expected str, got {type(text).__name__}"
        )
    return " ".join(text.split())
