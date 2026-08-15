# Inputs:
# - s: a string representing a base-10 integer, optionally with leading/trailing
#   whitespace and an optional leading '+' or '-' sign.
#
# Edge cases:
# - Leading/trailing whitespace should be ignored.
# - A leading '+' or '-' is allowed.
# - "0", "-0", and strings with leading zeros are valid.
# - Empty strings, whitespace-only strings, sign-only strings, and strings
#   containing non-digit characters are invalid.
#
# Failure modes:
# - Raise TypeError if s is not a string.
# - Raise ValueError if s does not contain a valid integer representation.

def string_to_int(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError("s must be a string")

    s = s.strip()
    if not s:
        raise ValueError("empty string is not a valid integer")

    sign = 1
    index = 0

    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        index = 1

    if index == len(s):
        raise ValueError("sign without digits is not a valid integer")

    value = 0
    for ch in s[index:]:
        if ch < "0" or ch > "9":
            raise ValueError(f"invalid character in integer string: {ch!r}")
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
