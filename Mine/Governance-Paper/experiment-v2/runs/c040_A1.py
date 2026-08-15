# Specification
# ----------------------------------------------------------------------
# Function: remove_extra_spaces(text)
#
# Purpose:
#   Collapse runs of whitespace into single spaces and strip leading/
#   trailing whitespace, returning a normalized string.
#
# Inputs:
#   text : str
#       The string to normalize. Must be a `str` instance.
#
# Output:
#   str
#       A new string where every maximal run of whitespace characters
#       is replaced by a single ASCII space (' '), with no leading or
#       trailing whitespace.
#
# Behavior / Definition of "extra spaces":
#   - "Whitespace" means any character matched by \s (spaces, tabs '\t',
#     newlines '\n', carriage returns '\r', form feeds, vertical tabs,
#     and Unicode whitespace).
#   - Internal runs of one-or-more whitespace chars -> single ' '.
#   - Leading and trailing whitespace -> removed entirely.
#
# Edge cases:
#   - "" (empty string)            -> "" 
#   - "   " (only whitespace)      -> ""
#   - "no extra spaces"            -> "no extra spaces" (unchanged)
#   - "  hello   world  "          -> "hello world"
#   - "tabs\tand\nnewlines"        -> "tabs and newlines"
#   - "mixed \t \n  types"         -> "mixed types"
#   - single word with no spaces   -> unchanged
#   - Unicode whitespace (e.g. NBSP, em space) is also collapsed.
#
# Failure modes:
#   - Non-str input (None, int, list, bytes, etc.) -> raise TypeError,
#     because whitespace semantics are only well-defined for `str`.
#     (We deliberately do NOT silently coerce, to avoid surprising
#     results like str(None) == "None".)
# ----------------------------------------------------------------------

import re

_WHITESPACE_RUN = re.compile(r"\s+")


def remove_extra_spaces(text):
    if not isinstance(text, str):
        raise TypeError(
            f"remove_extra_spaces() expected str, got {type(text).__name__}"
        )
    # Collapse any run of whitespace to a single space, then strip ends.
    return _WHITESPACE_RUN.sub(" ", text).strip()
