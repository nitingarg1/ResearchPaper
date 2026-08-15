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

    result = 0
    while i < len(s):
        if not ("0" <= s[i] <= "9"):
            raise ValueError(f"Invalid character: {s[i]}")
        result = result * 10 + (ord(s[i]) - ord("0"))
        i += 1

    return sign * result
