def str_to_int(s):
    """Convert a string to an integer.

    Reasoning about edge cases / failure modes:
    - None input -> not a string; raise TypeError.
    - Non-str types (bytes, int, float) -> reject with TypeError to keep contract strict.
    - Surrounding whitespace ("  42 ") -> strip it (mirrors int() behavior).
    - Empty string or whitespace-only -> no digits; raise ValueError.
    - Optional leading sign ('+'/'-') -> support exactly one, optionally after whitespace.
    - Sign with no digits ("-", "+") -> invalid; raise ValueError.
    - Internal spaces ("1 2"), embedded signs ("1-2"), commas ("1,000") -> invalid.
    - Underscores ("1_000") -> int() allows them, but they are easy to misuse;
      reject for a predictable, explicit contract.
    - Non-decimal digit characters (Unicode digits, letters) -> reject; ASCII 0-9 only.
    - Leading zeros ("007") -> valid, value 7.
    - Very large strings -> Python ints are arbitrary precision, so no overflow.
    - Result preserves sign and magnitude exactly.
    """
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError("cannot convert empty or whitespace-only string to int")

    sign = 1
    digits = text
    if text[0] in "+-":
        if text[0] == "-":
            sign = -1
        digits = text[1:]

    if not digits or not digits.isascii() or not digits.isdigit():
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    value = 0
    for ch in digits:
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
