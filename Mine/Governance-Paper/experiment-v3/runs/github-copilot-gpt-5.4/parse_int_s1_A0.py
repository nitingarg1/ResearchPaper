def string_to_int(s: str) -> int:
    s = s.strip()
    if not s:
        raise ValueError("Input string is empty")

    sign = 1
    i = 0

    if s[0] in "+-":
        if s[0] == "-":
            sign = -1
        i += 1

    if i == len(s):
        raise ValueError("No digits found")

    num = 0
    while i < len(s):
        if not s[i].isdigit():
            raise ValueError(f"Invalid character: {s[i]}")
        num = num * 10 + (ord(s[i]) - ord("0"))
        i += 1

    return sign * num
