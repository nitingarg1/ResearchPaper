# Specification
# -----------------------------------------------------------------------------
# Function: str_to_int
#
# Purpose: Convert a string representation of an integer into an int value.
#
# Inputs:
#   s : str
#       A string that may represent a base-10 integer. May include:
#         - optional surrounding whitespace (e.g. "  42  ")
#         - an optional leading sign ('+' or '-')
#         - digit characters '0'-'9'
#
# Output:
#   int
#       The integer value represented by the string.
#
# Edge cases:
#   - Leading / trailing whitespace -> stripped before parsing ("  42 " -> 42).
#   - Leading sign -> handled ("+7" -> 7, "-7" -> -7).
#   - Leading zeros -> allowed ("007" -> 7).
#   - Just a sign with no digits ("+", "-") -> invalid.
#   - Empty string or whitespace-only string -> invalid.
#   - "0" and "-0" -> 0.
#   - Internal whitespace or thousands separators ("1 000", "1,000") -> invalid.
#   - Non-digit characters ("4a2", "1.5", "0x1F") -> invalid.
#
# Failure modes:
#   - Input is not a str -> raise TypeError.
#   - String does not represent a valid base-10 integer -> raise ValueError.
# -----------------------------------------------------------------------------


def str_to_int(s):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError("cannot convert empty or whitespace-only string to int")

    sign = 1
    start = 0
    if text[0] in "+-":
        sign = -1 if text[0] == "-" else 1
        start = 1

    digits = text[start:]
    if not digits or not digits.isascii() or not digits.isdigit():
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    value = 0
    for ch in digits:
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
