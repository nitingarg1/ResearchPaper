# Specification
# Inputs:
# - value: a string representing an integer in base 10.
#
# Edge cases:
# - Leading and trailing whitespace are allowed.
# - A single leading "+" or "-" sign is allowed.
# - "0", "+0", and "-0" are valid and return 0.
# - Empty strings, whitespace-only strings, sign-only strings, and strings with
#   any non-digit characters (after an optional leading sign) are invalid.
#
# Failure modes:
# - Raise TypeError if value is not a string.
# - Raise ValueError if value does not contain a valid base-10 integer.

def string_to_int(value: str) -> int:
    if not isinstance(value, str):
        raise TypeError("value must be a string")

    s = value.strip()
    if not s:
        raise ValueError("value is empty or whitespace only")

    sign = 1
    index = 0

    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        index = 1
        if index == len(s):
            raise ValueError("value contains a sign but no digits")

    result = 0
    while index < len(s):
        ch = s[index]
        if ch < "0" or ch > "9":
            raise ValueError(f"invalid character: {ch!r}")
        result = result * 10 + (ord(ch) - ord("0"))
        index += 1

    return sign * result
