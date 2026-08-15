# ============================================================================
# SPECIFICATION: str_to_int(s, base=10)
# ============================================================================
#
# PURPOSE:
#   Convert a string representation of an integer into a Python int.
#
# INPUTS:
#   s    : str
#          The string to convert. May contain optional surrounding whitespace,
#          an optional leading sign ('+' or '-'), and digits valid for `base`.
#   base : int (default 10)
#          The numeric base to interpret digits in. Must be 0 or in [2, 36].
#          base=0 means auto-detect from prefix (0x->16, 0o->8, 0b->2, else 10).
#
# OUTPUT:
#   int  : The integer value represented by `s`.
#
# EDGE CASES (handled, return a valid int):
#   - Leading/trailing whitespace          -> stripped, e.g. "  42 " -> 42
#   - Explicit positive sign               -> "+7" -> 7
#   - Negative sign                        -> "-7" -> -7
#   - Very large numbers                   -> arbitrary precision (Python int)
#   - Zero with sign                       -> "-0" -> 0
#   - Base prefixes when base in {0,2,8,16}-> "0xFF" (base 16) -> 255
#   - Mixed-case hex digits                -> "0xaB" -> 171
#
# FAILURE MODES (raise an exception, do NOT return a sentinel):
#   - s is not a str                       -> TypeError
#   - base is not an int                   -> TypeError
#   - base is invalid (not 0 and not 2..36)-> ValueError
#   - Empty or whitespace-only string      -> ValueError
#   - Sign with no digits ("+", "-")       -> ValueError
#   - Non-digit / invalid characters       -> ValueError
#   - Float-like strings ("3.14", "1e5")   -> ValueError (no truncation)
#   - Internal whitespace ("1 000")        -> ValueError
#   All raised ValueErrors include the offending input for debuggability.
# ============================================================================


def str_to_int(s, base=10):
    # --- Type validation (failure modes) ---
    if not isinstance(s, str):
        raise TypeError(f"expected str, got {type(s).__name__}")
    if not isinstance(base, int) or isinstance(base, bool):
        raise TypeError(f"base must be int, got {type(base).__name__}")
    if base != 0 and not (2 <= base <= 36):
        raise ValueError(f"base must be 0 or in range [2, 36], got {base}")

    # --- Normalize whitespace (edge case) ---
    stripped = s.strip()
    if not stripped:
        raise ValueError(f"cannot convert empty/blank string to int: {s!r}")

    # --- Delegate to Python's int():
    #     it correctly handles sign, base prefixes, mixed-case digits,
    #     arbitrary precision, and rejects all invalid/float-like inputs. ---
    try:
        return int(stripped, base)
    except ValueError:
        raise ValueError(
            f"invalid literal for str_to_int with base {base}: {s!r}"
        ) from None
