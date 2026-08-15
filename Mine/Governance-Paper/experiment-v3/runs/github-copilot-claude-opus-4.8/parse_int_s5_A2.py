def str_to_int(s):
    """
    Convert a string to an integer.

    Reasoning about edge cases / failure modes:
    - None input: can't process -> TypeError.
    - Non-str input: only accept str -> TypeError.
    - Leading/trailing whitespace: should be ignored (e.g. "  42  ").
    - Optional sign: '+' or '-' allowed as the first char only.
    - Empty string or only-whitespace or sign-only ("", "   ", "+", "-"): invalid -> ValueError.
    - Internal/invalid characters ("4a2", "1 2", "3.5"): not a valid integer -> ValueError.
    - Underscores ("1_000"): Python's int() allows them; we reject for strict behavior.
    - Leading zeros ("007"): valid, equals 7.
    - Very large numbers: Python ints are arbitrary precision, so no overflow.
    """
    if not isinstance(s, str):
        raise TypeError(f"Expected str, got {type(s).__name__}")

    stripped = s.strip()
    if not stripped:
        raise ValueError(f"Cannot convert empty/blank string to int: {s!r}")

    body = stripped[1:] if stripped[0] in "+-" else stripped
    if not body.isdigit():
        raise ValueError(f"Invalid integer string: {s!r}")

    sign = -1 if stripped[0] == "-" else 1
    result = 0
    for ch in body:
        result = result * 10 + (ord(ch) - ord("0"))
    return sign * result
