def string_to_integer(s):
    s = s.strip()
    if not s:
        raise ValueError("Cannot convert empty string to integer")

    sign = 1
    index = 0

    if s[index] in ('+', '-'):
        if s[index] == '-':
            sign = -1
        index += 1

    if index >= len(s):
        raise ValueError("Invalid integer string: no digits found")

    result = 0
    for i in range(index, len(s)):
        char = s[i]
        if not char.isdigit():
            raise ValueError(f"Invalid character '{char}' in integer string")
        result = result * 10 + (ord(char) - ord('0'))

    return sign * result
