def string_to_int(s: str) -> int:
    # Handle non-string input early.
    if not isinstance(s, str):
        raise TypeError("Input must be a string")

    # Ignore surrounding whitespace.
    s = s.strip()
    if not s:
        raise ValueError("Input string is empty")

    # Handle optional sign.
    sign = 1
    index = 0
    if s[0] in "+-":
        if len(s) == 1:
            raise ValueError("Sign character must be followed by digits")
        sign = -1 if s[0] == "-" else 1
        index = 1

    # Parse digits and reject any invalid character.
    value = 0
    for ch in s[index:]:
        if ch < "0" or ch > "9":
            raise ValueError(f"Invalid character in input: {ch!r}")
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
