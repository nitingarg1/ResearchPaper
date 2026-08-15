# Specification: str_to_int
#
# Purpose:
#   Convert a string representation of an integer into a Python int.
#
# Inputs:
#   - s: the value to convert. Expected to be a str. May include:
#       * optional surrounding ASCII whitespace (stripped)
#       * optional leading sign: '+' or '-'
#       * decimal digits '0'-'9'
#
# Output:
#   - An int equal to the integer described by the string.
#
# Edge cases (must be handled correctly):
#   - "0", "-0", "+0"            -> 0
#   - Leading/trailing whitespace -> ignored ("  42  " -> 42)
#   - Explicit sign              -> "+7" -> 7, "-7" -> -7
#   - Leading zeros              -> "007" -> 7
#   - Very large numbers         -> supported (Python ints are arbitrary precision)
#
# Failure modes (must raise, not return a wrong value):
#   - s is not a str             -> TypeError
#   - Empty string or only whitespace                 -> ValueError
#   - Sign with no digits ("+", "-")                  -> ValueError
#   - Non-digit characters ("4a", "1.5", "1,000", "0x1F", "²") -> ValueError
#   - Internal whitespace ("1 2")                     -> ValueError
#
# Non-goals:
#   - No support for other bases (hex/oct/bin) or underscores.
#   - No support for Unicode digits beyond ASCII '0'-'9'.


def str_to_int(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError("cannot convert empty or whitespace-only string to int")

    sign = 1
    start = 0
    if text[0] in "+-":
        if text[0] == "-":
            sign = -1
        start = 1

    digits = text[start:]
    if not digits:
        raise ValueError(f"no digits found in {s!r}")

    if not all("0" <= ch <= "9" for ch in digits):
        raise ValueError(f"invalid integer literal: {s!r}")

    value = 0
    for ch in digits:
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
