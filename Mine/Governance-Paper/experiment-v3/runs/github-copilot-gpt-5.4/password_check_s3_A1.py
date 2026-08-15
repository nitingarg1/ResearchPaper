def is_strong_password(password: str) -> bool:
    # Specification
    # Inputs:
    # - password: a string to validate.
    #
    # Edge cases:
    # - Empty string should return False.
    # - Passwords shorter than 8 characters should return False.
    # - Passwords containing whitespace should return False.
    # - Passwords missing any required character category should return False.
    #
    # Failure modes:
    # - If password is not a string, raise TypeError.
    #
    # Strong password rules:
    # - At least 8 characters long.
    # - Contains at least one lowercase letter.
    # - Contains at least one uppercase letter.
    # - Contains at least one digit.
    # - Contains at least one non-alphanumeric character.
    # - Contains no whitespace.

    if not isinstance(password, str):
        raise TypeError("password must be a string")

    if len(password) < 8:
        return False

    has_lower = False
    has_upper = False
    has_digit = False
    has_special = False

    for ch in password:
        if ch.isspace():
            return False
        if ch.islower():
            has_lower = True
        elif ch.isupper():
            has_upper = True
        elif ch.isdigit():
            has_digit = True
        else:
            has_special = True

    return has_lower and has_upper and has_digit and has_special
