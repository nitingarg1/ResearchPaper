# Specification:
# Inputs:
# - s: a string representing an integer, optionally with leading/trailing whitespace
#   and an optional leading '+' or '-' sign.
#
# Edge cases:
# - Empty string or whitespace-only string.
# - Strings with only a sign ('+' or '-').
# - Leading zeros (for example, '00012').
# - Negative numbers and explicit positive numbers.
#
# Failure modes:
# - Raise TypeError if s is not a string.
# - Raise ValueError if s does not contain a valid integer representation
#   after trimming whitespace.

def string_to_int(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError("input must be a string")

    s = s.strip()
    if not s:
        raise ValueError("input string is empty")

    sign = 1
    start = 0

    if s[0] == "+":
        start = 1
    elif s[0] == "-":
        sign = -1
        start = 1

    if start == len(s):
        raise ValueError("input contains only a sign")

    value = 0
    for ch in s[start:]:
        if ch < "0" or ch > "9":
            raise ValueError(f"invalid character in input: {ch!r}")
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
