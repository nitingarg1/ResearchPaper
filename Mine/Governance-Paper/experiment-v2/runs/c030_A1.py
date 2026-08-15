# SPECIFICATION
# =============
#
# Function: remove_extra_spaces
#
# Purpose:
#   Collapse runs of whitespace within a text string into single spaces
#   and strip leading/trailing whitespace.
#
# INPUTS
#   text : str
#       The input string to normalize. May contain spaces, tabs, newlines,
#       and other whitespace characters.
#
# OUTPUT
#   str : A new string with all internal whitespace runs collapsed to a
#         single ASCII space and no leading/trailing whitespace.
#
# EDGE CASES
#   1. Empty string ""                 -> returns ""
#   2. String of only whitespace "   " -> returns ""
#   3. Leading/trailing whitespace     -> stripped ("  hi  " -> "hi")
#   4. Multiple internal spaces        -> collapsed ("a    b" -> "a b")
#   5. Mixed whitespace (tabs/newlines)-> treated as whitespace and collapsed
#                                         ("a\t\nb" -> "a b")
#   6. Single word with no spaces      -> returned unchanged ("word" -> "word")
#   7. Unicode whitespace              -> str.split() handles Unicode
#                                         whitespace (e.g. non-breaking space
#                                         U+00A0 is NOT split by default; only
#                                         standard whitespace is collapsed).
#
# FAILURE MODES
#   1. text is None                    -> raises TypeError (explicit check)
#   2. text is not a str (int, list…)  -> raises TypeError (explicit check)
#
# NOTES
#   - Uses str.split() with no arguments, which splits on any run of
#     whitespace and discards empty strings, then rejoins with " ".
#     This naturally handles all collapsing and stripping in one step.


def remove_extra_spaces(text):
    if not isinstance(text, str):
        raise TypeError(
            f"text must be a str, got {type(text).__name__}"
        )
    return " ".join(text.split())
