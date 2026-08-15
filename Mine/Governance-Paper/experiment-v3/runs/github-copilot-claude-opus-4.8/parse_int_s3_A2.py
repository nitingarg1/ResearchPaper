def str_to_int(s):
    """
    Convert a string to an integer, mimicking Python's int() behavior.

    Reasoning about edge cases and failure modes:
    - None input -> raise TypeError (can't parse a non-string).
    - Non-string input (e.g. already an int/float) -> raise TypeError to keep
      contract strict; we only accept strings here.
    - Surrounding whitespace (spaces, tabs, newlines) -> should be stripped.
    - Empty string or whitespace-only -> invalid, raise ValueError.
    - Optional leading sign: '+' or '-' -> handle, but a lone '+'/'-' is invalid.
    - Internal whitespace or signs (e.g. '1 2', '1-2', '--5') -> invalid.
    - Non-digit characters / letters (e.g. '12a', 'abc') -> invalid.
    - Unicode digits (e.g. Arabic-Indic '٤') -> Python's int() accepts these;
      we mirror that by validating with str.isdigit() per char after the sign,
      then converting digit-by-digit via unicodedata to stay faithful.
    - Leading zeros (e.g. '007') -> valid, equals 7.
    - Very large numbers -> Python ints are arbitrary precision, so no overflow.
    """
    import unicodedata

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
    if not digits:  # lone sign with no digits
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    result = 0
    for ch in digits:
        if not ch.isdigit():
            raise ValueError(f"invalid literal for str_to_int: {s!r}")
        result = result * 10 + unicodedata.digit(ch)

    return sign * result
