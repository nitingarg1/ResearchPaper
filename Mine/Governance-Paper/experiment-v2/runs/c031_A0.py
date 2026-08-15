def str_to_int(s):
    s = s.strip()
    if not s:
        raise ValueError("empty string")
    sign = 1
    i = 0
    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        i = 1
    if i == len(s):
        raise ValueError(f"invalid literal for int: {s!r}")
    result = 0
    for ch in s[i:]:
        if not ch.isdigit():
            raise ValueError(f"invalid literal for int: {s!r}")
        result = result * 10 + (ord(ch) - ord("0"))
    return sign * result
