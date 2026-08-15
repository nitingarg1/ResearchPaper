# SPECIFICATION
# =============
# Function: normalize_spaces
# Purpose: Remove extra spaces from text, collapsing runs of whitespace
#          into single spaces and trimming leading/trailing whitespace.
#
# INPUTS
# ------
# - text (str): The input string to normalize.
#
# OUTPUT
# ------
# - (str): A new string where:
#     * Leading and trailing whitespace is removed.
#     * Every internal run of one or more whitespace characters
#       (spaces, tabs, newlines, etc.) is collapsed to a single space.
#
# EDGE CASES
# ----------
# - Empty string ""            -> returns "".
# - String of only spaces "   " -> returns "".
# - Single word "hello"         -> returns "hello" (unchanged).
# - Mixed whitespace "a\t\nb"   -> returns "a b" (tabs/newlines -> single space).
# - Leading/trailing spaces     -> stripped.
# - Already-normalized text     -> returned unchanged.
# - Unicode whitespace          -> handled if it is recognized by str.split().
#
# FAILURE MODES
# -------------
# - text is None                -> raise TypeError.
# - text is not a str (int,     -> raise TypeError, because we require a
#   list, bytes, etc.)             well-defined character sequence.


def normalize_spaces(text):
    if not isinstance(text, str):
        raise TypeError(f"text must be a str, got {type(text).__name__}")
    # str.split() with no args splits on any run of whitespace and
    # discards empty strings, handling leading/trailing/internal cases.
    return " ".join(text.split())
