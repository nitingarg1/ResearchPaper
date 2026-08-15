# ============================================================================
# SPECIFICATION
# ============================================================================
#
# Function: str_to_int(s)
# Purpose: Convert a string representation of an integer into an int value.
#
# ----------------------------------------------------------------------------
# INPUTS
# ----------------------------------------------------------------------------
#   s : str
#       A string expected to contain a base-10 integer.
#       Accepted forms:
#         - Optional surrounding ASCII whitespace (stripped): "  42  "
#         - Optional single leading sign: "+" or "-"
#         - One or more decimal digits 0-9: "0", "007", "12345"
#
# ----------------------------------------------------------------------------
# OUTPUT
# ----------------------------------------------------------------------------
#   int
#       The parsed integer value. Python ints are arbitrary precision, so
#       there is no overflow ceiling.
#
# ----------------------------------------------------------------------------
# EDGE CASES (handled, return a valid int)
# ----------------------------------------------------------------------------
#   - Leading/trailing whitespace ........ "  42 "   -> 42
#   - Explicit positive sign ............. "+42"     -> 42
#   - Negative sign ...................... "-42"     -> -42
#   - Leading zeros ...................... "007"     -> 7
#   - Zero with sign ..................... "-0"      -> 0
#   - Very large numbers ................. "9" * 100 -> (big int, no overflow)
#
# ----------------------------------------------------------------------------
# FAILURE MODES (raise an exception, never return a wrong value silently)
# ----------------------------------------------------------------------------
#   - Non-str input (int, None, list, ...) -> TypeError
#   - Empty string or whitespace-only ..... -> ValueError
#   - Sign with no digits ("+", "-") ...... -> ValueError
#   - Internal whitespace ("4 2") ......... -> ValueError
#   - Non-digit characters ("4a", "3.5") .. -> ValueError
#   - Unicode digits ("４２") .............. -> ValueError (ASCII 0-9 only)
#   - Underscores ("1_000") ............... -> ValueError
#
# ----------------------------------------------------------------------------
# DESIGN NOTES
# ----------------------------------------------------------------------------
#   - Parsing is done manually (digit-by-digit) rather than delegating to
#     int(s) so that behavior is explicit and matches this spec exactly
#     (e.g. int() accepts underscores and Unicode digits; we reject them).
#   - On failure we raise; we never return a sentinel like 0 or None, which
#     would be ambiguous with the valid value 0.
# ============================================================================


def str_to_int(s):
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    text = s.strip()
    if not text:
        raise ValueError(f"cannot convert empty/whitespace string: {s!r}")

    sign = 1
    start = 0
    if text[0] in "+-":
        sign = -1 if text[0] == "-" else 1
        start = 1

    digits = text[start:]
    if not digits:
        raise ValueError(f"sign with no digits: {s!r}")

    value = 0
    for ch in digits:
        if not ("0" <= ch <= "9"):
            raise ValueError(f"invalid character {ch!r} in {s!r}")
        value = value * 10 + (ord(ch) - ord("0"))

    return sign * value
