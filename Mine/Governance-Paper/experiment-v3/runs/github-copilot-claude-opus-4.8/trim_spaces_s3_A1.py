# SPECIFICATION
# ------------------------------------------------------------------
# Function: normalize_spaces(text)
#
# PURPOSE
#   Remove "extra" whitespace from a string: collapse runs of
#   internal whitespace into a single space, and strip leading and
#   trailing whitespace.
#
# INPUTS
#   text : str
#       The input string to normalize. May contain spaces, tabs,
#       newlines, or other Unicode whitespace.
#
# OUTPUT
#   str
#       A new string where:
#         - leading/trailing whitespace is removed
#         - every internal run of one-or-more whitespace chars
#           is replaced by exactly one ASCII space (' ')
#
# EDGE CASES
#   1. Empty string ""            -> ""
#   2. All-whitespace "   \t\n"   -> ""
#   3. Single word "hello"        -> "hello" (unchanged)
#   4. Leading/trailing spaces    -> stripped
#   5. Mixed whitespace types     -> tabs/newlines treated as spaces
#       (e.g. "a\t\nb"            -> "a b")
#   6. Multiple spaces between     -> collapsed to one
#       (e.g. "a    b"            -> "a b")
#   7. Non-breaking spaces / other Unicode whitespace are collapsed
#      too (str.split() with no args splits on all Unicode whitespace).
#
# FAILURE MODES
#   1. text is None              -> raise TypeError (explicit, clear)
#   2. text is not a str (e.g.
#      int, list, bytes)         -> raise TypeError
#   3. Does NOT mutate the input (strings are immutable; returns new).
# ------------------------------------------------------------------


def normalize_spaces(text):
    if not isinstance(text, str):
        raise TypeError(
            f"text must be a str, got {type(text).__name__}"
        )
    # str.split() with no arguments splits on any run of whitespace
    # and discards empty strings, handling leading/trailing/internal
    # whitespace in one step. join with single spaces.
    return " ".join(text.split())
