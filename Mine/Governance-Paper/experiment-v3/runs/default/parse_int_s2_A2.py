def str_to_int(s):
    """Convert a string to an integer.

    Edge cases / failure modes considered:
    - None input -> raise TypeError.
    - Non-str input -> raise TypeError.
    - Surrounding whitespace -> stripped.
    - Optional leading sign (+ or -) -> handled.
    - Empty string or only-sign / only-whitespace -> raise ValueError.
    - Non-digit characters -> raise ValueError.
    - Unicode digits (e.g. Arabic-Indic) -> rejected to keep behavior predictable.
    - Leading zeros (e.g. "007") -> accepted, yields 7.
    - Arbitrarily large numbers -> fine, Python ints are unbounded.
    """
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError("cannot convert empty or whitespace-only string")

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
