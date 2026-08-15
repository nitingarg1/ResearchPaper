# SPECIFICATION
# -----------------------------------------------------------------------------
# Function: str_to_int
#
# Purpose:
#   Convert a string representation of an integer into a Python int.
#
# INPUTS:
#   s    : str  - the string to convert. May contain optional surrounding
#                 whitespace, an optional leading sign ('+' or '-'), and a
#                 sequence of decimal digits (0-9).
#   base : int  - the numeric base for conversion (default 10). Must be in the
#                 range 2..36 inclusive, or 0 to auto-detect from a prefix
#                 (0x, 0o, 0b).
#
# RETURNS:
#   int - the integer value represented by the string.
#
# EDGE CASES:
#   - Leading/trailing whitespace -> stripped before parsing ("  42 " -> 42).
#   - Explicit positive sign      -> accepted ("+7" -> 7).
#   - Negative sign               -> accepted ("-7" -> -7).
#   - Zero with sign              -> accepted ("-0" -> 0, "+0" -> 0).
#   - Very large magnitudes       -> supported natively (Python ints are
#                                    arbitrary precision).
#   - Bases other than 10         -> "ff" base 16 -> 255; "0x1A" base 0 -> 26.
#   - Underscores as digit separators are NOT accepted (kept strict).
#
# FAILURE MODES (raise instead of returning a wrong value):
#   - s is not a str                       -> TypeError.
#   - base is not an int                   -> TypeError.
#   - base out of range (not 0 and <2/>36) -> ValueError.
#   - Empty string or only whitespace      -> ValueError.
#   - Only a sign with no digits ("+","-") -> ValueError.
#   - Contains non-digit chars / floats    -> ValueError ("12.5", "12a", "1 2").
# -----------------------------------------------------------------------------


def str_to_int(s, base=10):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")
    if not isinstance(base, int) or isinstance(base, bool):
        raise TypeError(f"base must be an int, got {type(base).__name__}")
    if base != 0 and not (2 <= base <= 36):
        raise ValueError(f"base must be 0 or in range 2..36, got {base}")

    stripped = s.strip()
    if not stripped:
        raise ValueError("cannot convert empty or whitespace-only string")

    if "_" in stripped:
        raise ValueError(f"invalid literal for str_to_int with base {base}: {s!r}")

    try:
        return int(stripped, base)
    except ValueError:
        raise ValueError(
            f"invalid literal for str_to_int with base {base}: {s!r}"
        ) from None
