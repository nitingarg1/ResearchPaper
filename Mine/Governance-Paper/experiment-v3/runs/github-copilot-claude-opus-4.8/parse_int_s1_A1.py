# SPECIFICATION
# -----------------------------------------------------------------------------
# Function: str_to_int
#
# Purpose:
#   Convert a string representation of an integer into a Python int.
#
# INPUTS:
#   s : str
#       The string to convert. May contain:
#         - optional surrounding whitespace
#         - an optional leading sign ('+' or '-')
#         - one or more decimal digits (0-9)
#   base : int (optional, default=10)
#       The numeric base for conversion, in range [2, 36] or 0.
#       Base 0 infers the base from a prefix (0x, 0o, 0b).
#
# OUTPUT:
#   int
#       The integer value represented by the string.
#
# EDGE CASES:
#   - Leading/trailing whitespace        -> stripped and ignored ("  42 " -> 42)
#   - Leading sign                       -> handled ("+7" -> 7, "-7" -> -7)
#   - Sign-only string ("+", "-")        -> invalid, raises ValueError
#   - Empty string or whitespace-only    -> invalid, raises ValueError
#   - Zero with sign ("-0", "+0")        -> 0
#   - Leading zeros ("007")              -> 7 (base 10)
#   - Very large numbers                 -> supported (Python ints are arbitrary precision)
#   - Underscores ("1_000")              -> rejected (stricter than int() by default)
#
# FAILURE MODES (all raise exceptions, no silent failures):
#   - s is not a str                     -> TypeError
#   - s contains non-digit characters    -> ValueError
#   - s is empty / sign-only / whitespace-> ValueError
#   - base is out of valid range         -> ValueError
# -----------------------------------------------------------------------------


def str_to_int(s, base=10):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    if base != 0 and not (2 <= base <= 36):
        raise ValueError(f"base must be 0 or in range [2, 36], got {base}")

    stripped = s.strip()
    if stripped == "" or stripped in ("+", "-"):
        raise ValueError(f"invalid literal for str_to_int: {s!r}")

    if "_" in stripped:
        raise ValueError(f"underscores not allowed: {s!r}")

    try:
        return int(stripped, base)
    except ValueError:
        raise ValueError(f"invalid literal for str_to_int with base {base}: {s!r}")
