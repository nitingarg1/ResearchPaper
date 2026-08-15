def string_to_int(s):
    """
    Convert a string to an integer.

    Reasoning about edge cases and failure modes:
    - None input -> can't process; raise TypeError.
    - Non-string input (already int, float, etc.) -> reject to keep contract clear; raise TypeError.
    - Surrounding whitespace ("  42  ") -> should be tolerated; strip it.
    - Empty string or whitespace-only ("") -> no digits; raise ValueError.
    - Leading sign ("+7", "-7") -> must be handled; only one sign, only at the front.
    - Lone sign ("+", "-") -> no digits after sign; raise ValueError.
    - Internal/trailing junk ("4a", "1.5", "1,000") -> not a valid integer; raise ValueError.
    - Underscores ("1_000") -> Python's int() allows these; reject for a strict, predictable contract.
    - Unicode digits / non-ASCII ("４２", "²") -> int() may accept some; restrict to ASCII 0-9 only.
    - Very large numbers ("9" * 1000) -> Python ints are arbitrary precision, so fine.
    - Leading zeros ("007") -> valid, value is 7.
    """
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError(f"cannot convert empty/blank string to int: {s!r}")

    body = text[1:] if text[0] in "+-" else text
    if not body or not body.isascii() or not body.isdigit():
        raise ValueError(f"invalid literal for string_to_int: {s!r}")

    sign = -1 if text[0] == "-" else 1
    return sign * int(body)
