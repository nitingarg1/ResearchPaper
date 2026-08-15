# ─────────────────────────────────────────────────────────────────────────────
# SPECIFICATION: str_to_int
# ─────────────────────────────────────────────────────────────────────────────
#
# Purpose:
#   Convert a string representation of an integer into a Python int.
#
# Inputs:
#   - s (str): the string to convert.
#   - base (int, optional): numeric base, 2..36 or 0. Default 10.
#       base == 0 means infer base from prefix (0x/0o/0b), else decimal.
#
# Accepted format (after stripping surrounding ASCII whitespace):
#   - Optional single leading sign: '+' or '-'.
#   - One or more digits valid for the given base.
#   - Optional underscores between digits as visual separators (e.g. "1_000").
#   - Optional base prefix when base is 0 or matches (0x, 0o, 0b), case-insensitive.
#
# Output:
#   - int: the parsed integer value (arbitrary precision; Python ints are unbounded).
#
# Edge cases:
#   - Surrounding whitespace -> trimmed and ignored.
#   - Leading sign only ("+", "-") -> invalid.
#   - Leading zeros ("007") -> valid, equals 7 (in base 10).
#   - Empty string or whitespace-only -> invalid.
#   - Underscore at start/end or doubled ("_1", "1_", "1__2") -> invalid.
#   - Very large numbers -> supported (no overflow).
#   - Mixed-case hex digits ("0xFf") -> valid.
#   - Unicode digits / non-ASCII -> rejected (ASCII-only by design).
#
# Failure modes (raise instead of returning a silent/incorrect value):
#   - TypeError: if `s` is not a str, or `base` is not an int.
#   - ValueError: if `base` is not 0 and not in range 2..36.
#   - ValueError: if the string is empty, malformed, or contains characters
#       that are not valid digits for the base.
# ─────────────────────────────────────────────────────────────────────────────


def str_to_int(s, base=10):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")
    if not isinstance(base, int) or isinstance(base, bool):
        raise TypeError(f"base must be int, got {type(base).__name__}")
    if base != 0 and not (2 <= base <= 36):
        raise ValueError(f"base must be 0 or in range 2..36, got {base}")

    # Strip only ASCII whitespace; reject non-ASCII / unicode-digit input.
    stripped = s.strip(" \t\n\r\v\f")
    if not stripped:
        raise ValueError(f"cannot convert empty/whitespace string to int: {s!r}")
    if not stripped.isascii():
        raise ValueError(f"non-ASCII characters not allowed: {s!r}")

    # int() already enforces: single optional sign, valid prefix handling for
    # base 0/2/8/16, underscore separator rules, and digit validity per base.
    # We delegate to it for correctness, but normalize the error message.
    try:
        return int(stripped, base)
    except ValueError:
        raise ValueError(f"invalid literal for base {base}: {s!r}") from None
