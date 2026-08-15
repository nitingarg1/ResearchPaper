def string_to_int(s: str) -> int:
    # Handle surrounding whitespace, optional sign, empty input, and invalid characters.
    if not isinstance(s, str):
        raise TypeError("Input must be a string")

    s = s.strip()
    if not s:
        raise ValueError("Input string is empty")

    sign = 1
    index = 0

    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        index = 1

    if index == len(s):
        raise ValueError("Input contains only a sign")

    value = 0
    while index < len(s):
        ch = s[index]
        if ch < "0" or ch > "9":
            raise ValueError(f"Invalid character: {ch}")
        value = value * 10 + (ord(ch) - ord("0"))
        index += 1

    return sign * value
