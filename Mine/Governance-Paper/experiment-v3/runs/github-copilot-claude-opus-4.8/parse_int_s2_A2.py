def str_to_int(s):
    """Convert a string to an integer, mimicking int(str) semantics.

    Edge cases / failure modes considered:
    - None input            -> TypeError (can't parse None)
    - Non-string input      -> TypeError
    - Empty / whitespace-only -> ValueError
    - Surrounding whitespace -> stripped and ignored
    - Optional leading sign  -> '+' or '-'
    - Sign with no digits    -> ValueError ('+', '-', '  -  ')
    - Non-digit characters   -> ValueError ('12a', '1.5', '1_000')
    - Unicode digits         -> rejected to keep behavior predictable (ASCII only)
    - Leading zeros          -> allowed ('007' -> 7)
    - Arbitrarily large ints -> fine, Python ints are unbounded
    """
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    sign = 1
    start = 0
    if text[0] in "+-":
        if text[0] == "-":
            sign = -1
        start = 1

    digits = text[start:]
    if not digits or not all("0" <= c <= "9" for c in digits):
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    result = 0
    for c in digits:
        result = result * 10 + (ord(c) - ord("0"))

    return sign * result
