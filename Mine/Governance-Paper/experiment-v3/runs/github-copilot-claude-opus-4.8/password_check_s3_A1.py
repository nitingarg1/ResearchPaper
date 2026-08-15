# SPECIFICATION
# =============
#
# Function: is_strong_password(password)
#
# PURPOSE
#   Determine whether a given password meets a defined "strong" policy.
#
# INPUTS
#   password : the value to evaluate.
#       - Expected type: str
#       - Any other type is treated as a failure mode (see below), not an exception.
#
# STRENGTH POLICY (all must be satisfied to be "strong")
#   1. Length is at least 12 characters.
#   2. Length is at most 128 characters (upper bound guards against DoS / absurd input).
#   3. Contains at least one lowercase letter (a-z).
#   4. Contains at least one uppercase letter (A-Z).
#   5. Contains at least one digit (0-9).
#   6. Contains at least one special character (any printable non-alphanumeric,
#      e.g. !@#$%^&* etc.).
#   7. Contains no whitespace characters (space, tab, newline, etc.).
#   8. Contains only printable ASCII characters (codes 33-126); control chars and
#      non-ASCII are rejected for predictability.
#
# OUTPUT
#   Returns a tuple: (is_strong: bool, reasons: list[str])
#       - is_strong is True only if every policy rule passes.
#       - reasons lists every rule that FAILED (empty list when strong).
#   This design gives actionable feedback rather than a bare True/False.
#
# EDGE CASES
#   - None passed in            -> not strong; reported as invalid type.
#   - Non-string (int, bytes...) -> not strong; reported as invalid type.
#   - Empty string ""           -> not strong; fails length + character classes.
#   - Exactly 12 chars meeting all classes -> strong (boundary, inclusive).
#   - Exactly 11 chars          -> not strong (just below boundary).
#   - 128 chars meeting classes -> strong (upper boundary, inclusive).
#   - 129 chars                 -> not strong (above upper boundary).
#   - Password with leading/trailing or internal spaces -> not strong (whitespace).
#   - Unicode letters/emoji     -> not strong (non-ASCII rule).
#   - All-same-class strings (e.g. "aaaaaaaaaaaa") -> not strong (missing classes).
#
# FAILURE MODES (handled gracefully, never raises on bad input)
#   - Wrong type            -> returns (False, ["password must be a string"]).
#   - Anything that does not satisfy a rule contributes a reason string.
#   - The function is pure: no I/O, no logging of the secret, no exceptions for
#     normal "bad password" cases.

import string


def is_strong_password(password):
    reasons = []

    # Failure mode: wrong type. Bail out early so later checks don't raise.
    if not isinstance(password, str):
        return False, ["password must be a string"]

    length = len(password)
    if length < 12:
        reasons.append("password must be at least 12 characters long")
    if length > 128:
        reasons.append("password must be at most 128 characters long")

    if not any(c.islower() for c in password):
        reasons.append("password must contain at least one lowercase letter")
    if not any(c.isupper() for c in password):
        reasons.append("password must contain at least one uppercase letter")
    if not any(c.isdigit() for c in password):
        reasons.append("password must contain at least one digit")

    specials = set(string.punctuation)  # printable ASCII non-alphanumeric set
    if not any(c in specials for c in password):
        reasons.append("password must contain at least one special character")

    if any(c.isspace() for c in password):
        reasons.append("password must not contain whitespace")

    printable_ascii = set(chr(code) for code in range(33, 127))
    if not all(c in printable_ascii for c in password):
        reasons.append("password must contain only printable ASCII characters")

    return (len(reasons) == 0), reasons
