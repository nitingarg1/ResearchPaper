# ============================================================================
# SPECIFICATION: is_strong_password
# ============================================================================
#
# PURPOSE:
#   Determine whether a given password meets a defined "strong" policy.
#
# ----------------------------------------------------------------------------
# INPUTS:
# ----------------------------------------------------------------------------
#   password : str
#       The candidate password to evaluate.
#
#   Optional policy parameters (with sensible defaults):
#   min_length     : int  -- minimum number of characters (default 12)
#   max_length     : int  -- maximum number of characters (default 128)
#   require_lower  : bool -- require at least one lowercase letter (default True)
#   require_upper  : bool -- require at least one uppercase letter (default True)
#   require_digit  : bool -- require at least one digit (default True)
#   require_symbol : bool -- require at least one non-alphanumeric char (default True)
#
# ----------------------------------------------------------------------------
# OUTPUT:
# ----------------------------------------------------------------------------
#   (is_strong, reasons) : tuple[bool, list[str]]
#       is_strong -- True only if ALL active policy checks pass.
#       reasons   -- list of human-readable strings describing each failed
#                    check. Empty list when is_strong is True.
#
# ----------------------------------------------------------------------------
# EDGE CASES:
# ----------------------------------------------------------------------------
#   - None input            -> not a string; fail gracefully (no exception).
#   - Non-str input (int…)  -> fail gracefully with a clear reason.
#   - Empty string ("")     -> fails length (and all character-class) checks.
#   - Whitespace-only       -> counts toward length; still fails class checks.
#   - Leading/trailing space-> allowed (spaces are valid chars), but a password
#                              that is ONLY whitespace fails character classes.
#   - Unicode letters       -> str.isupper()/islower() handle Unicode; a Unicode
#                              letter with no case (e.g. CJK) counts as neither
#                              upper nor lower, and is treated as a "symbol"
#                              only if it is non-alphanumeric.
#   - Unicode digits        -> str.isdigit() accepts Unicode digits.
#   - Exactly min_length    -> passes the length lower bound (inclusive).
#   - Exactly max_length    -> passes the length upper bound (inclusive).
#   - All checks disabled    -> any non-empty-policy string is "strong"
#                              (only length still applies).
#
# ----------------------------------------------------------------------------
# FAILURE MODES (how it can fail, and how each is handled):
# ----------------------------------------------------------------------------
#   F1. Input is not a string        -> return (False, ["password must be a string"]).
#   F2. Too short                    -> reason added; not strong.
#   F3. Too long                     -> reason added; not strong.
#   F4. Missing required lowercase   -> reason added; not strong.
#   F5. Missing required uppercase   -> reason added; not strong.
#   F6. Missing required digit       -> reason added; not strong.
#   F7. Missing required symbol      -> reason added; not strong.
#   - The function NEVER raises on bad input; it reports via the reasons list.
#   - Misconfigured policy (min_length > max_length) raises ValueError, since
#     that is a programmer error, not user input.
# ============================================================================


def is_strong_password(
    password,
    min_length=12,
    max_length=128,
    require_lower=True,
    require_upper=True,
    require_digit=True,
    require_symbol=True,
):
    # Guard against programmer misconfiguration (not user error).
    if min_length > max_length:
        raise ValueError("min_length cannot be greater than max_length")

    reasons = []

    # F1: Non-string input is rejected without raising.
    if not isinstance(password, str):
        return False, ["password must be a string"]

    length = len(password)

    # F2 / F3: Length bounds (inclusive on both ends).
    if length < min_length:
        reasons.append(f"password must be at least {min_length} characters long")
    if length > max_length:
        reasons.append(f"password must be at most {max_length} characters long")

    # Single pass to classify characters.
    has_lower = has_upper = has_digit = has_symbol = False
    for ch in password:
        if ch.islower():
            has_lower = True
        elif ch.isupper():
            has_upper = True
        elif ch.isdigit():
            has_digit = True
        elif not ch.isalnum():  # non-alphanumeric -> treated as a symbol
            has_symbol = True

    # F4-F7: Character-class requirements (only when active in policy).
    if require_lower and not has_lower:
        reasons.append("password must contain at least one lowercase letter")
    if require_upper and not has_upper:
        reasons.append("password must contain at least one uppercase letter")
    if require_digit and not has_digit:
        reasons.append("password must contain at least one digit")
    if require_symbol and not has_symbol:
        reasons.append("password must contain at least one symbol")

    return (len(reasons) == 0), reasons


if __name__ == "__main__":
    samples = [
        "abc",                      # too short, missing classes
        "password",                 # missing upper, digit, symbol
        "Password1",                # too short (9), missing symbol
        "Password123!",            # strong (12 chars, all classes)
        "        ",                 # whitespace only -> fails classes
        None,                       # non-string
        12345,                      # non-string
        "Str0ng!Passw0rd",         # strong
    ]
    for s in samples:
        ok, why = is_strong_password(s)
        print(f"{repr(s):<22} -> strong={ok} reasons={why}")
