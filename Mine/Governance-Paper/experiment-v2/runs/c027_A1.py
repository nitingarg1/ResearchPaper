# ============================================================================
# SPECIFICATION
# ============================================================================
#
# Function: is_strong_password(password)
#
# PURPOSE:
#   Determine whether a given password meets a defined set of strength rules.
#
# ----------------------------------------------------------------------------
# INPUTS
# ----------------------------------------------------------------------------
#   password : str
#       The password string to evaluate.
#
# ----------------------------------------------------------------------------
# OUTPUT
# ----------------------------------------------------------------------------
#   (bool, list[str])
#       - bool: True if password satisfies ALL rules, False otherwise.
#       - list[str]: human-readable reasons for each failed rule
#                    (empty list when the password is strong).
#
# ----------------------------------------------------------------------------
# STRENGTH RULES (all must pass)
# ----------------------------------------------------------------------------
#   1. Minimum length of 12 characters.
#   2. Maximum length of 128 characters (guard against DoS / hashing abuse).
#   3. At least one lowercase letter (a-z).
#   4. At least one uppercase letter (A-Z).
#   5. At least one digit (0-9).
#   6. At least one special character (non-alphanumeric, e.g. !@#$%).
#   7. No whitespace characters (space, tab, newline, etc.).
#   8. No more than 2 identical characters in a row (e.g. "aaa" is rejected).
#
# ----------------------------------------------------------------------------
# EDGE CASES
# ----------------------------------------------------------------------------
#   - Empty string ""            -> fails (too short).
#   - None                       -> failure mode (see below), not a valid input.
#   - Non-str input (int, list)  -> failure mode (see below).
#   - Exactly 12 chars           -> length boundary passes.
#   - Exactly 128 chars          -> max-length boundary passes.
#   - 129 chars                  -> fails max-length.
#   - Unicode letters/symbols    -> handled via Python's str methods;
#                                   non-ASCII "special" chars count as special.
#   - Leading/trailing spaces    -> fails whitespace rule.
#   - "aA1!aA1!aA1!"             -> passes all rules.
#
# ----------------------------------------------------------------------------
# FAILURE MODES
# ----------------------------------------------------------------------------
#   - Input is not a str         -> raise TypeError.
#   - Input is None              -> raise TypeError (subset of "not a str").
#   These are programmer errors, distinct from a merely "weak" password,
#   so they are signaled by exceptions rather than a False return value.
# ============================================================================

import string


def is_strong_password(password):
    # Failure mode: reject non-string input (includes None).
    if not isinstance(password, str):
        raise TypeError(
            f"password must be a str, got {type(password).__name__}"
        )

    reasons = []

    # Rule 1 & 2: length bounds.
    if len(password) < 12:
        reasons.append("Password must be at least 12 characters long.")
    if len(password) > 128:
        reasons.append("Password must be at most 128 characters long.")

    # Rule 3-6: character-class requirements.
    if not any(c.islower() for c in password):
        reasons.append("Password must contain at least one lowercase letter.")
    if not any(c.isupper() for c in password):
        reasons.append("Password must contain at least one uppercase letter.")
    if not any(c.isdigit() for c in password):
        reasons.append("Password must contain at least one digit.")

    special_chars = set(string.punctuation)
    if not any(c in special_chars for c in password):
        reasons.append("Password must contain at least one special character.")

    # Rule 7: no whitespace.
    if any(c.isspace() for c in password):
        reasons.append("Password must not contain whitespace characters.")

    # Rule 8: no more than 2 identical characters in a row.
    for i in range(len(password) - 2):
        if password[i] == password[i + 1] == password[i + 2]:
            reasons.append(
                "Password must not contain a character repeated "
                "more than twice in a row."
            )
            break

    return (len(reasons) == 0, reasons)
