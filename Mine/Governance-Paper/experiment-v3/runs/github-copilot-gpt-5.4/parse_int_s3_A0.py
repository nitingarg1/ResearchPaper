def string_to_int(s: str) -> int:
    s = s.strip()
    if not s:
        raise ValueError("Input string is empty")

    sign = 1
    index = 0

    if s[0] in "+-":
        if s[0] == "-":
            sign = -1
        index += 1

    if index == len(s):
        raise ValueError("No digits found")

    result = 0
    while index < len(s):
        if not ("0" <= s[index] <= "9"):
            raise ValueError(f"Invalid character: {s[index]}")
        result = result * 10 + (ord(s[index]) - ord("0"))
        index += 1

    return sign * result
