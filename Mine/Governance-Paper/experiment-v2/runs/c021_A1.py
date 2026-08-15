# ============================================================================
# SPECIFICATION
# ============================================================================
#
# Function: str_to_int
# Purpose:  Convert a string representation of an integer into an int.
#
# ----------------------------------------------------------------------------
# INPUTS
# ----------------------------------------------------------------------------
#   s : str
#       A string expected to contain an integer in base 10.
#       Accepted forms:
#         - Optional surrounding whitespace: "  42  "
#         - Optional leading sign: "+7", "-7"
#         - One or more decimal digits: "0", "123", "00042"
#         - Optional underscores as digit group separators (Python-style),
#           but only BETWEEN digits: "1_000" -> 1000
#
# ----------------------------------------------------------------------------
# OUTPUT
# ----------------------------------------------------------------------------
#   int
#       The integer value represented by the string.
#
# ----------------------------------------------------------------------------
# EDGE CASES
# ----------------------------------------------------------------------------
#   - Leading/trailing whitespace is stripped: " 42 " -> 42
#   - Explicit positive sign is allowed:        "+42" -> 42
#   - Negative numbers:                         "-42" -> -42
#   - Leading zeros are allowed:                "007" -> 7
#   - Negative zero normalizes to zero:         "-0"  -> 0
#   - Arbitrarily large integers (Python ints are unbounded): "9" * 100 works
#   - Underscores between digits are allowed:   "1_000" -> 1000
#
# ----------------------------------------------------------------------------
# FAILURE MODES (raise instead of returning a wrong/garbage value)
# ----------------------------------------------------------------------------
#   - TypeError  if `s` is not a str (e.g., None, 42, [1, 2]).
#   - ValueError if the (stripped) string is empty: "" or "   ".
#   - ValueError if the string contains non-digit characters after the
#       optional sign: "12a", "4.5", "0x1F", "1e3", "abc".
#   - ValueError if it is only a sign with no digits: "+", "-".
#   - ValueError for misplaced underscores: "_1", "1_", "1__0".
#       (We delegate this validation to int(s, 10), which enforces the rules.)
#
# DESIGN NOTE
#   We validate the input type ourselves (to give a clear TypeError), then
#   defer numeric parsing to the built-in int(s, 10). This reuses Python's
#   well-tested base-10 parser, which already enforces the sign, digit, and
#   underscore-placement rules described above and raises ValueError on
#   malformed input.
# ============================================================================


def str_to_int(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")

    stripped = s.strip()
    if not stripped:
        raise ValueError("cannot convert empty string to int")

    try:
        return int(stripped, 10)
    except ValueError:
        raise ValueError(f"invalid integer string: {s!r}") from None
