# ============================================================================
# SPECIFICATION: is_strong_password
# ============================================================================
#
# PURPOSE:
#   Determine whether a given password meets a defined set of strength rules.
#
# ----------------------------------------------------------------------------
# INPUTS:
#   password (str): The candidate password to evaluate.
#   min_length (int, optional): Minimum required length. Default = 8.
#   max_length (int, optional): Maximum allowed length. Default = 128.
#       - Upper bound guards against DoS via extremely long inputs and
#         aligns with common policy (e.g., bcrypt's 72-byte practical limit).
#
# OUTPUT:
#   (bool, list[str]) tuple:
#     - bool: True if the password satisfies ALL rules, else False.
#     - list[str]: Human-readable reasons for each failed rule.
#                  Empty list when the password is strong.
#
# ----------------------------------------------------------------------------
# STRENGTH RULES (all must pass):
#   1. Length is within [min_length, max_length].
#   2. Contains at least one lowercase letter (a-z).
#   3. Contains at least one uppercase letter (A-Z).
#   4. Contains at least one digit (0-9).
#   5. Contains at least one special (non-alphanumeric, non-space) character.
#   6. Contains no whitespace characters (space, tab, newline, etc.).
#
# ----------------------------------------------------------------------------
# EDGE CASES:
#   - Empty string ("")            -> fails (too short).
#   - None                         -> fails gracefully via type check, no crash.
#   - Non-str input (int, bytes…)  -> fails gracefully via type check.
#   - All same character class     -> fails (missing other classes).
#   - Leading/trailing/embedded
#     whitespace                   -> fails (whitespace rule).
#   - Unicode letters (e.g., 'é')  -> NOT counted as lower/upper for ASCII
#                                     rules; treated as "special" only if
#                                     non-alphanumeric. Documented limitation:
#                                     this checker is ASCII-class oriented.
#   - Exactly min_length / max_length -> inclusive bounds, both pass length.
#   - Very long string (> max)     -> fails (too long), evaluated cheaply.
#
# ----------------------------------------------------------------------------
# FAILURE MODES (how it can go wrong & how we guard):
#   - TypeError on None / wrong type:
#       Guarded by explicit isinstance(password, str) check returning a
#       structured failure instead of raising.
#   - Silent acceptance of whitespace-padded passwords:
#       Explicitly rejected by Rule 6.
#   - Unbounded input cost:
#       Bounded by max_length; length checked before per-character scanning
#       would still be O(n) but n is capped by policy at the caller level.
#   - Misleading boolean-only result:
#       Mitigated by returning reasons so callers can surface actionable
#       feedback to users.
#   - Ambiguous "special character" definition:
#       Defined precisely as: not alphanumeric AND not whitespace.
#
# ----------------------------------------------------------------------------
# NON-GOALS:
#   - Does NOT check against breached-password lists or dictionaries.
#   - Does NOT estimate entropy or detect predictable patterns (e.g., "Aa1!").
#   - Does NOT enforce locale-specific or Unicode-aware casing.
# ============================================================================

from typing import List, Tuple


def is_strong_password(
    password: str,
    min_length: int = 8,
    max_length: int = 128,
) -> Tuple[bool, List[str]]:
    """Check whether `password` is strong. Returns (is_strong, reasons)."""
    reasons: List[str] = []

    # --- Failure-mode guard: non-string / None input ---
    if not isinstance(password, str):
        return False, ["Password must be a string."]

    # --- Rule 1: Length bounds (inclusive) ---
    length = len(password)
    if length < min_length:
        reasons.append(f"Password must be at least {min_length} characters.")
    elif length > max_length:
        reasons.append(f"Password must be at most {max_length} characters.")

    # --- Rules 2-6: Character-class scan (single pass) ---
    has_lower = has_upper = has_digit = has_special = False
    has_whitespace = False

    for ch in password:
        if ch.isspace():
            has_whitespace = True
        elif "a" <= ch <= "z":
            has_lower = True
        elif "A" <= ch <= "Z":
            has_upper = True
        elif "0" <= ch <= "9":
            has_digit = True
        elif not ch.isalnum():
            # Non-alphanumeric, non-space => special character.
            has_special = True

    if not has_lower:
        reasons.append("Password must contain a lowercase letter (a-z).")
    if not has_upper:
        reasons.append("Password must contain an uppercase letter (A-Z).")
    if not has_digit:
        reasons.append("Password must contain a digit (0-9).")
    if not has_special:
        reasons.append("Password must contain a special character.")
    if has_whitespace:
        reasons.append("Password must not contain whitespace.")

    return (len(reasons) == 0), reasons


if __name__ == "__main__":
    samples = [
        "Str0ng!Pass",   # strong
        "weak",          # too short, missing classes
        "alllowercase1!",# missing uppercase
        "NoSpecial123",  # missing special
        "Has Space1!",   # contains whitespace
        "",              # empty
        None,            # non-string
    ]
    for s in samples:
        ok, why = is_strong_password(s)
        print(f"{str(s)!r:20} -> {ok} {why}")
