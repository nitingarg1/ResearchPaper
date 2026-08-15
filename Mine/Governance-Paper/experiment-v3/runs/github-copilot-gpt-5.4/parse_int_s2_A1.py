# Inputs:
# - s: a string representing a base-10 integer, optionally surrounded by whitespace
#   and optionally starting with '+' or '-'
#
# Edge cases:
# - Leading/trailing whitespace
# - Positive/negative sign
# - Zero and strings with leading zeros
# - Empty string after trimming
# - Sign with no digits
#
# Failure modes:
# - Raise TypeError if s is not a string
# - Raise ValueError if s does not contain a valid base-10 integer representation

def string_to_int(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError("input must be a string")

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
    while index < len(s):
        ch = s[index]
        if ch < "0" or ch > "9":
            raise ValueError(f"invalid character in integer string: {ch!r}")
        value = value * 10 + (ord(ch) - ord("0"))
        index += 1

    return sign * value
