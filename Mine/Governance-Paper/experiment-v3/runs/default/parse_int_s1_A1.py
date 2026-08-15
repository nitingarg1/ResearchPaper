# SPECIFICATION
# ------------------------------------------------------------------
# Function: str_to_int
# Purpose : Convert a string representation of an integer into a Python int.
#
# INPUTS
#   - s: str
#       A string expected to contain an integer in base 10.
#       May include surrounding whitespace and an optional leading
#       sign ('+' or '-').
#
# RETURNS
#   - int: the integer value represented by the string.
#
# EDGE CASES (handled, return a valid int)
#   - Leading/trailing whitespace          -> stripped before parsing ("  42 " -> 42)
#   - Leading sign                          -> "+7" -> 7, "-7" -> -7
#   - Leading zeros                         -> "007" -> 7
#   - Zero variants                         -> "0", "-0", "+0" -> 0
#   - Large values                          -> arbitrary precision (Python int has no fixed width)
#
# FAILURE MODES (raise exceptions, do NOT return a sentinel)
#   - s is not a str                        -> TypeError
#   - Empty or whitespace-only string       -> ValueError
#   - Only a sign with no digits ("+", "-") -> ValueError
#   - Non-digit characters (e.g. "12a",     -> ValueError
#     "3.14", "1,000", "0x1F", "one")
#   - Internal whitespace ("1 2")           -> ValueError
# ------------------------------------------------------------------


def str_to_int(s):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    stripped = s.strip()
    if not stripped:
        raise ValueError("cannot convert empty or whitespace-only string to int")

    body = stripped[1:] if stripped[0] in "+-" else stripped
    if not body.isdigit():
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    sign = -1 if stripped[0] == "-" else 1
    result = 0
    for ch in body:
        result = result * 10 + (ord(ch) - ord("0"))
    return sign * result
