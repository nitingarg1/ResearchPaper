def is_strong_password(password):
    # ---------------------------------------------------------------------
    # SPECIFICATION
    # ---------------------------------------------------------------------
    #
    # Purpose:
    #   Determine whether a given password meets a defined "strong" standard.
    #
    # Inputs:
    #   password : str
    #       The candidate password to evaluate.
    #
    # Output:
    #   (bool, list[str])
    #       - bool: True if the password satisfies ALL strength rules.
    #       - list[str]: Human-readable reasons for any failures
    #                    (empty list when the password is strong).
    #
    # Strength rules (ALL must hold):
    #   1. Length is at least 12 characters.
    #   2. Contains at least one lowercase letter (a-z).
    #   3. Contains at least one uppercase letter (A-Z).
    #   4. Contains at least one digit (0-9).
    #   5. Contains at least one special character (non-alphanumeric, e.g. !@#$).
    #   6. Contains no whitespace characters (space, tab, newline, etc.).
    #
    # Edge cases:
    #   - Empty string ("")        -> not strong (fails length + composition).
    #   - None                     -> not strong; reported as invalid input.
    #   - Non-string input (int,   -> not strong; reported as invalid input
    #     bytes, list, etc.)          rather than raising an exception.
    #   - Exactly 12 chars         -> length rule passes (boundary is inclusive).
    #   - 11 chars                 -> length rule fails (boundary check).
    #   - Unicode letters/digits   -> only ASCII a-z, A-Z, 0-9 count toward
    #                                 the lowercase/uppercase/digit rules;
    #                                 other Unicode chars count as "special"
    #                                 unless they are whitespace.
    #   - Leading/trailing spaces  -> fail the whitespace rule (not trimmed).
    #
    # Failure modes (and how they are handled):
    #   - Invalid type / None      -> return (False, ["Password must be a string."]);
    #                                 no exception is raised.
    #   - Multiple rule violations -> all violated rules are reported in the
    #                                 returned list.
    # ---------------------------------------------------------------------

    if not isinstance(password, str):
        return (False, ["Password must be a string."])

    reasons = []

    if len(password) < 12:
        reasons.append("Password must be at least 12 characters long.")

    if not any("a" <= c <= "z" for c in password):
        reasons.append("Password must contain at least one lowercase letter.")

    if not any("A" <= c <= "Z" for c in password):
        reasons.append("Password must contain at least one uppercase letter.")

    if not any("0" <= c <= "9" for c in password):
        reasons.append("Password must contain at least one digit.")

    if not any((not c.isalnum()) and (not c.isspace()) for c in password):
        reasons.append("Password must contain at least one special character.")

    if any(c.isspace() for c in password):
        reasons.append("Password must not contain whitespace characters.")

    return (len(reasons) == 0, reasons)
