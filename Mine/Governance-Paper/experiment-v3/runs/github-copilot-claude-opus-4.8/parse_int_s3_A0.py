def string_to_integer(s):
    s = s.strip()
    if not s:
        raise ValueError("empty string")

    sign = 1
    index = 0
    if s[index] in ('+', '-'):
        if s[index] == '-':
            sign = -1
        index += 1

    digits = s[index:]
    if not digits or not digits.isdigit():
        raise ValueError(f"invalid literal for integer conversion: {s!r}")

    result = 0
    for char in digits:
        result = result * 10 + (ord(char) - ord('0'))

    return sign * result
