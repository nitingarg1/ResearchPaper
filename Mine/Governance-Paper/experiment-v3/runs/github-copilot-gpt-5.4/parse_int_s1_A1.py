# Inputs:
# - s: a string representing a base-10 integer, optionally with leading/trailing
#   whitespace and an optional leading '+' or '-' sign.
#
# Edge cases:
# - Empty string after trimming whitespace.
# - String contains only a sign and no digits.
# - Leading zeros.
# - Negative zero (e.g. "-0"), which should return 0.
#
# Failure modes:
# - Raise TypeError if s is not a string.
# - Raise ValueError if s does not contain a valid base-10 integer representation.

def string_to_int(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError("s must be a string")

    s = s.strip()
    if not s:
        raise ValueError("input string is empty")

    sign = 1
    index = 0

    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        index = 1

    if index == len(s):
        raise ValueError("sign character must be followed by digits")

    value = 0
    for ch in s[index:]:
        if ch < "0" or ch > "9":
            raise ValueError(f"invalid character: {ch!r}")
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
