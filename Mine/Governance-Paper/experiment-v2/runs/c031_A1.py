# Specification: str_to_int(s)
# -----------------------------------------------------------------------------
# Purpose:
#   Convert a string representation of an integer into a Python int.
#
# Inputs:
#   s : str
#       A string expected to contain an integer in base 10.
#       Accepts optional surrounding whitespace.
#       Accepts an optional leading sign ('+' or '-').
#       Digits must be ASCII 0-9.
#
# Output:
#   int : the integer value represented by s.
#
# Edge cases (must be handled correctly):
#   - Leading/trailing whitespace ......... " 42 "   -> 42
#   - Explicit positive sign .............. "+42"    -> 42
#   - Negative sign ....................... "-42"    -> -42
#   - Zero ................................ "0"      -> 0
#   - Signed zero ......................... "-0"     -> 0
#   - Leading zeros ....................... "007"    -> 7
#   - Large values (no fixed width; Python ints are arbitrary precision)
#
# Failure modes (must raise, not return a wrong value):
#   - s is not a str ...................... -> TypeError
#   - Empty or whitespace-only string ..... -> ValueError
#   - Sign with no digits ("+", "-") ...... -> ValueError
#   - Non-digit characters ("4a", "1.5") .. -> ValueError
#   - Internal whitespace ("4 2") ......... -> ValueError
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
    if not digits:
        raise ValueError(f"no digits found in {s!r}")
    if not digits.isascii() or not digits.isdigit():
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    value = 0
    for ch in digits:
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
