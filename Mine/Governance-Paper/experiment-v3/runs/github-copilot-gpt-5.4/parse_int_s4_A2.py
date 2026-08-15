def string_to_int(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError("input must be a string")

    s = s.strip()
    if not s:
        raise ValueError("input string is empty")

    sign = 1
    index = 0

    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        index = 1

    if index == len(s):
        raise ValueError("sign character must be followed by digits")

    value = 0
    for ch in s[index:]:
        if not ("0" <= ch <= "9"):
            raise ValueError(f"invalid character: {ch!r}")
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
