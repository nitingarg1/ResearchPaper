def is_strong_password(password):
    """
    Specification
    -------------
    Inputs:
      - password: any object. Only `str` is accepted as a valid password;
        any non-str input (None, int, bytes, etc.) is treated as a failure.

    Definition of "strong" (all must hold):
      - Length is at least 12 characters.
      - Contains at least one lowercase letter (a-z).
      - Contains at least one uppercase letter (A-Z).
      - Contains at least one digit (0-9).
      - Contains at least one special character (any printable, non-alphanumeric,
        non-whitespace character, e.g. !@#$%^&*).
      - Contains no whitespace characters (spaces, tabs, newlines).

    Edge cases:
      - Empty string -> not strong (fails length).
      - Exactly 12 chars meeting all rules -> strong (boundary inclusive).
      - 11 chars meeting all other rules -> not strong (length boundary).
      - Unicode letters (e.g. accented chars) -> NOT counted as lower/upper for
        this check; only ASCII a-z / A-Z satisfy the case requirements.
      - Leading/trailing/internal whitespace -> not strong.
      - All-same-category string (e.g. all digits) -> not strong (missing categories).

    Failure modes (return False, never raise on bad input):
      - password is None or not a str -> False.
      - Any single rule above is unmet -> False.

    Output:
      - Returns bool: True only if every rule is satisfied, else False.
    """
    if not isinstance(password, str):
        return False
    if len(password) < 12:
        return False
    if any(c.isspace() for c in password):
        return False

    has_lower = any("a" <= c <= "z" for c in password)
    has_upper = any("A" <= c <= "Z" for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(
        (not c.isalnum()) and (not c.isspace()) and c.isprintable()
        for c in password
    )

    return has_lower and has_upper and has_digit and has_special
