def is_strong_password(password):
    # SPECIFICATION
    # -------------
    # Purpose: Determine whether a password meets strength requirements.
    #
    # Inputs:
    #   password : the value to check. Expected to be a str.
    #
    # Strength rules (ALL must be satisfied):
    #   1. Length >= 12 characters.
    #   2. Contains at least one lowercase letter (a-z).
    #   3. Contains at least one uppercase letter (A-Z).
    #   4. Contains at least one digit (0-9).
    #   5. Contains at least one special (non-alphanumeric) character.
    #   6. Contains no whitespace (space, tab, newline, etc.).
    #
    # Return value:
    #   (bool, list[str]) -> (is_strong, reasons)
    #     is_strong : True only if every rule passes.
    #     reasons   : list of human-readable messages for each failed rule;
    #                 empty when the password is strong.
    #
    # Edge cases:
    #   - Empty string "" -> fails (too short, missing all character classes).
    #   - None or non-str input -> not a valid password; returns
    #     (False, ["Password must be a string."]) rather than raising,
    #     so callers get a predictable result.
    #   - Exactly 12 chars meeting all classes -> passes (boundary).
    #   - 11 chars meeting all classes -> fails on length (boundary).
    #   - Unicode letters: only ASCII a-z / A-Z count toward the
    #     lowercase/uppercase rules; non-ASCII letters count as "special".
    #   - Leading/trailing/internal whitespace -> fails rule 6.
    #
    # Failure modes (defensively handled):
    #   - Wrong type (int, list, None) -> return (False, reason), no exception.
    #   - Very long inputs -> handled in O(n) single pass; no DoS-prone regex.

    if not isinstance(password, str):
        return (False, ["Password must be a string."])

    reasons = []

    has_lower = False
    has_upper = False
    has_digit = False
    has_special = False
    has_whitespace = False

    for ch in password:
        if ch.isspace():
            has_whitespace = True
        elif "a" <= ch <= "z":
            has_lower = True
        elif "A" <= ch <= "Z":
            has_upper = True
        elif ch.isdigit():
            has_digit = True
        else:
            has_special = True

    if len(password) < 12:
        reasons.append("Password must be at least 12 characters long.")
    if not has_lower:
        reasons.append("Password must contain a lowercase letter.")
    if not has_upper:
        reasons.append("Password must contain an uppercase letter.")
    if not has_digit:
        reasons.append("Password must contain a digit.")
    if not has_special:
        reasons.append("Password must contain a special character.")
    if has_whitespace:
        reasons.append("Password must not contain whitespace.")

    return (len(reasons) == 0, reasons)
