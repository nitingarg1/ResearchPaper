# Specification
# -------------
# Function: str_to_int
#
# Purpose:
#   Convert a string representation of a (base-10) integer into a Python int.
#
# Inputs:
#   s : str
#       The string to convert. May contain optional surrounding whitespace
#       and an optional leading sign ('+' or '-').
#
# Returns:
#   int
#       The integer value represented by the string.
#
# Edge cases (handled, valid input):
#   - Leading/trailing whitespace:        "  42  "   -> 42
#   - Explicit positive sign:             "+42"      -> 42
#   - Negative sign:                      "-42"      -> -42
#   - Zero with sign:                     "-0", "+0" -> 0
#   - Leading zeros:                      "007"      -> 7
#   - Very large magnitudes:              arbitrary precision (Python int).
#
# Failure modes (raise exceptions, invalid input):
#   - Wrong type (not a str):             raise TypeError
#   - Empty or whitespace-only string:    raise ValueError
#   - Sign with no digits ("+", "-"):     raise ValueError
#   - Non-digit characters ("4a", "1.0",
#     "1,000", "0x1F", "12 34"):          raise ValueError
#   - Internal whitespace:                raise ValueError
#
# Notes:
#   - Base-10 only; does not interpret hex/octal/binary prefixes.
#   - Does not accept Unicode digit separators or non-ASCII digits.


def str_to_int(s):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError("cannot convert empty or whitespace-only string")

    sign = 1
    start = 0
    if text[0] in "+-":
        if text[0] == "-":
            sign = -1
        start = 1

    digits = text[start:]
    if not digits or not digits.isascii() or not digits.isdigit():
        raise ValueError(f"invalid integer literal: {s!r}")

    value = 0
    for ch in digits:
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
