def string_to_integer(s):
    s = s.strip()
    if not s:
        raise ValueError("empty string")

    index = 0
    sign = 1
    if s[index] in ('+', '-'):
        sign = -1 if s[index] == '-' else 1
        index += 1

    digits = s[index:]
    if not digits or not digits.isdigit():
        raise ValueError(f"invalid literal for integer: {s!r}")

    result = 0
    for char in digits:
        result = result * 10 + (ord(char) - ord('0'))

    return sign * result
