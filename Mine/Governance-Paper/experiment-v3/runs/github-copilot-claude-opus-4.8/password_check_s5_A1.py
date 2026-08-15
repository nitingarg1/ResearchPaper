# SPECIFICATION
# =============
#
# Function: is_strong_password(password)
#
# Purpose:
#   Determine whether a given password meets a defined "strong password" policy.
#
# -----------------------------------------------------------------------------
# INPUTS
# -----------------------------------------------------------------------------
#   password : the value to evaluate.
#       - Expected type: str
#       - Any other type is treated as a failure mode (see below), not a crash.
#
# -----------------------------------------------------------------------------
# POLICY (what makes a password "strong")
# -----------------------------------------------------------------------------
#   A password is considered strong if and only if ALL of the following hold:
#     1. Minimum length of 12 characters.
#     2. Maximum length of 128 characters (guards against DoS / absurd input).
#     3. Contains at least one lowercase letter (a-z).
#     4. Contains at least one uppercase letter (A-Z).
#     5. Contains at least one digit (0-9).
#     6. Contains at least one special character (non-alphanumeric, e.g. !@#$%).
#     7. Contains no whitespace characters (space, tab, newline, etc.).
#
# -----------------------------------------------------------------------------
# OUTPUT
# -----------------------------------------------------------------------------
#   Returns a tuple: (is_strong: bool, reasons: list[str])
#       - is_strong: True if all policy rules pass, otherwise False.
#       - reasons:   empty list when strong; otherwise human-readable strings
#                    describing each unmet rule (useful for user feedback).
#
# -----------------------------------------------------------------------------
# EDGE CASES
# -----------------------------------------------------------------------------
#   - Empty string ("")                  -> fails (too short, missing classes).
#   - Exactly 12 chars meeting all rules -> passes (boundary inclusive).
#   - Exactly 128 chars meeting all rules-> passes (boundary inclusive).
#   - 129+ chars                         -> fails (exceeds max length).
#   - Unicode letters (e.g. "é", "Ä")    -> counted via str.isupper/islower;
#                                           treated consistently, no crash.
#   - All special characters only        -> fails (missing letters/digits).
#   - Leading/trailing spaces            -> fails (whitespace not allowed).
#
# -----------------------------------------------------------------------------
# FAILURE MODES (handled gracefully, never raise)
# -----------------------------------------------------------------------------
#   - password is None                   -> (False, ["Password must be a string."])
#   - password is not a str (int, bytes) -> (False, ["Password must be a string."])
#   - Function never raises on bad input; all problems are reported in `reasons`.
# =============================================================================


def is_strong_password(password):
    reasons = []

    # Failure mode: wrong type / None.
    if not isinstance(password, str):
        return (False, ["Password must be a string."])

    # Length checks.
    if len(password) < 12:
        reasons.append("Password must be at least 12 characters long.")
    if len(password) > 128:
        reasons.append("Password must be no more than 128 characters long.")

    # Character-class checks.
    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any((not c.isalnum()) and (not c.isspace()) for c in password)
    has_whitespace = any(c.isspace() for c in password)

    if not has_lower:
        reasons.append("Password must contain at least one lowercase letter.")
    if not has_upper:
        reasons.append("Password must contain at least one uppercase letter.")
    if not has_digit:
        reasons.append("Password must contain at least one digit.")
    if not has_special:
        reasons.append("Password must contain at least one special character.")
    if has_whitespace:
        reasons.append("Password must not contain whitespace characters.")

    return (len(reasons) == 0, reasons)
