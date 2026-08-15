def string_to_integer(s):
    s = s.strip()
    if not s:
        raise ValueError("empty string")

    sign = 1
    index = 0
    if s[0] in ('+', '-'):
        sign = -1 if s[0] == '-' else 1
        index = 1

    if index >= len(s):
        raise ValueError(f"invalid literal for string_to_integer: {s!r}")

    result = 0
    for i in range(index, len(s)):
        ch = s[i]
        if not ch.isdigit():
            raise ValueError(f"invalid literal for string_to_integer: {s!r}")
        result = result * 10 + (ord(ch) - ord('0'))

    return sign * result
