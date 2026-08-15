# ============================================================================
# SPECIFICATION
# ============================================================================
#
# Function: is_strong_password
#
# Purpose:
#   Determine whether a given password meets a defined strength policy.
#
# ---------------------------------------------------------------------------
# INPUTS
# ---------------------------------------------------------------------------
#   password (str): The candidate password to evaluate.
#   min_length (int, optional): Minimum allowed length. Default = 8.
#   max_length (int, optional): Maximum allowed length. Default = 64.
#                               (Caps length to mitigate DoS on hashing and
#                                to reject pathological inputs.)
#
# ---------------------------------------------------------------------------
# STRENGTH POLICY (all must hold for password to be "strong")
# ---------------------------------------------------------------------------
#   1. Length is within [min_length, max_length].
#   2. Contains at least one lowercase letter (a-z).
#   3. Contains at least one uppercase letter (A-Z).
#   4. Contains at least one digit (0-9).
#   5. Contains at least one special (non-alphanumeric, non-whitespace) char.
#   6. Contains NO whitespace characters (space, tab, newline, etc.).
#
# ---------------------------------------------------------------------------
# OUTPUT
# ---------------------------------------------------------------------------
#   Returns a tuple: (is_strong: bool, reasons: list[str])
#     - is_strong: True only if every policy rule is satisfied.
#     - reasons:   Empty list when strong; otherwise a list of human-readable
#                  strings describing each failed rule. (Useful for UX/feedback
#                  without leaking the password itself.)
#
# ---------------------------------------------------------------------------
# EDGE CASES
# ---------------------------------------------------------------------------
#   - Empty string ("")            -> too short; multiple failures.
#   - None                         -> invalid type (see Failure Modes).
#   - Non-str input (int, bytes…)  -> invalid type (see Failure Modes).
#   - Password of exactly min_length / max_length -> boundary accepted.
#   - Password = max_length + 1    -> rejected (too long).
#   - Unicode letters (e.g. "é")   -> NOT counted as lower/upper for policy
#                                     rules 2/3 (ASCII-only checks) to keep the
#                                     policy predictable; they ARE treated as
#                                     "special" only if non-alphanumeric.
#   - Leading/trailing whitespace  -> rejected (rule 6); password is NOT
#                                     trimmed, since whitespace is significant.
#   - All-same-class strings
#       ("aaaaaaaa", "12345678")   -> rejected (missing required classes).
#
# ---------------------------------------------------------------------------
# FAILURE MODES (defensive handling)
# ---------------------------------------------------------------------------
#   - password is None or not a str        -> raise TypeError.
#   - min_length/max_length not ints       -> raise TypeError.
#   - min_length < 1                        -> raise ValueError.
#   - max_length < min_length               -> raise ValueError.
#   - Function never raises on "weak" input; weakness is reported via the
#     returned (False, reasons) tuple, not via exceptions.
# ============================================================================

import string


def is_strong_password(password, min_length=8, max_length=64):
    # --- Validate configuration arguments (programmer errors -> raise) ---
    if not isinstance(min_length, int) or isinstance(min_length, bool):
        raise TypeError("min_length must be an int")
    if not isinstance(max_length, int) or isinstance(max_length, bool):
        raise TypeError("max_length must be an int")
    if min_length < 1:
        raise ValueError("min_length must be >= 1")
    if max_length < min_length:
        raise ValueError("max_length must be >= min_length")

    # --- Validate the password input (invalid type -> raise) ---
    if password is None or not isinstance(password, str):
        raise TypeError("password must be a non-None str")

    reasons = []

    # Rule 1: length bounds
    if len(password) < min_length:
        reasons.append(f"Password must be at least {min_length} characters long.")
    elif len(password) > max_length:
        reasons.append(f"Password must be at most {max_length} characters long.")

    # Rule 6: no whitespace (checked early; affects readability of feedback)
    if any(ch in string.whitespace for ch in password):
        reasons.append("Password must not contain whitespace characters.")

    # Rules 2-5: character-class requirements (ASCII-scoped for predictability)
    if not any(ch in string.ascii_lowercase for ch in password):
        reasons.append("Password must contain at least one lowercase letter.")
    if not any(ch in string.ascii_uppercase for ch in password):
        reasons.append("Password must contain at least one uppercase letter.")
    if not any(ch in string.digits for ch in password):
        reasons.append("Password must contain at least one digit.")

    # "Special" = not alphanumeric and not whitespace.
    if not any((not ch.isalnum()) and (ch not in string.whitespace) for ch in password):
        reasons.append("Password must contain at least one special character.")

    return (len(reasons) == 0, reasons)
