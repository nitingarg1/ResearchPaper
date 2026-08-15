# Specification: string_to_int
#
# Inputs:
#   s: a string expected to represent a base-10 integer.
#       May include surrounding whitespace and an optional
#       leading '+' or '-' sign (e.g. "  -42 ", "+7", "100").
#
# Edge cases:
#   - Leading/trailing whitespace -> stripped before parsing ("  10  " -> 10).
#   - Optional leading sign: "+5" -> 5, "-5" -> -5.
#   - Just a sign with no digits ("+", "-") -> invalid.
#   - Empty string or whitespace-only string -> invalid.
#   - Zero and leading zeros: "007" -> 7, "-0" -> 0.
#   - Very large magnitudes -> fine, Python ints are unbounded.
#
# Failure modes (raise ValueError with a clear message):
#   - Input is not a str (e.g. None, float, bytes) -> TypeError.
#   - Non-digit characters in the body ("12a", "3.14", "1,000", "0x1F").
#   - Internal whitespace ("1 2").
#   - Sign present but no digits.
#
# Contract:
#   - Returns a Python int on success.
#   - Raises TypeError for non-str input.
#   - Raises ValueError for any malformed numeric string.


def string_to_int(s):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    trimmed = s.strip()
    if not trimmed:
        raise ValueError("cannot convert empty or whitespace-only string to int")

    sign = 1
    body = trimmed
    if body[0] in "+-":
        if body[0] == "-":
            sign = -1
        body = body[1:]

    if not body:
        raise ValueError(f"no digits found in {s!r}")

    if not body.isdigit():
        raise ValueError(f"invalid integer literal: {s!r}")

    result = 0
    for ch in body:
        result = result * 10 + (ord(ch) - ord("0"))

    return sign * result
