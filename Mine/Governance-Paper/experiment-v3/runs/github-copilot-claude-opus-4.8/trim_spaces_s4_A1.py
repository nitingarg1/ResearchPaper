# SPECIFICATION
# ----------------------------------------------------------------------
# Function: remove_extra_spaces(text)
#
# Purpose:
#   Collapse runs of whitespace within a string down to single spaces
#   and strip leading/trailing whitespace.
#
# Inputs:
#   - text: a string. The raw text that may contain redundant whitespace
#     (multiple spaces, tabs, newlines, leading/trailing spaces).
#
# Output:
#   - A new string where every run of one-or-more whitespace characters
#     is replaced by a single space (' '), with no leading or trailing
#     whitespace.
#
# Edge cases:
#   - Empty string ""            -> returns "" (nothing to collapse).
#   - String of only whitespace  -> returns "" (collapses to nothing,
#                                    then strip removes it).
#   - No extra spaces            -> returns the string essentially
#                                    unchanged (already normalized).
#   - Leading/trailing spaces    -> removed.
#   - Tabs, newlines, other      -> treated as whitespace and collapsed
#     unicode whitespace            into a single regular space.
#   - Single character / word    -> returned as-is (after strip).
#
# Failure modes:
#   - text is None or not a str  -> raise TypeError, since whitespace
#                                    normalization is only defined for
#                                    strings.
# ----------------------------------------------------------------------

import re


def remove_extra_spaces(text):
    if not isinstance(text, str):
        raise TypeError(f"Expected str, got {type(text).__name__}")
    return re.sub(r"\s+", " ", text).strip()
