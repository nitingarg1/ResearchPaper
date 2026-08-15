def str_to_int(s):
    """
    Convert a string to an integer, mimicking Python's int() behavior.

    Reasoning about edge cases and failure modes:
    - None input -> TypeError (can't process).
    - Non-str input -> TypeError (we only handle strings here).
    - Surrounding whitespace (spaces, tabs, newlines) should be stripped.
    - Optional leading sign: '+' or '-'.
    - Empty string or just a sign (''/'+'/'-') -> ValueError.
    - Internal whitespace or embedded non-digits ('1 2', '12a') -> ValueError.
    - Underscores as digit separators ('1_000') are allowed by int(),
      but ONLY between digits, not leading/trailing/doubled -> ValueError.
    - Unicode digits ('١٢٣') are accepted by int(); we delegate to int()
      so behavior stays consistent.
    - Very large values are fine: Python ints are arbitrary precision.
    - Floats/scientific notation ('1.0', '1e3') are NOT valid integers -> ValueError.

    Rather than re-implementing all of int()'s parsing rules (sign handling,
    underscores, unicode digits), we validate input type and delegate the
    actual base-10 parsing to int(), which is correct and battle-tested.
    """
    if not isinstance(s, str):
        raise TypeError(
            f"expected str, got {type(s).__name__}"
        )
    try:
        return int(s, 10)
    except ValueError:
        raise ValueError(f"invalid literal for integer conversion: {s!r}")
