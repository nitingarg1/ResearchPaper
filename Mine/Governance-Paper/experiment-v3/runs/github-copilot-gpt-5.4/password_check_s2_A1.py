def is_strong_password(password):
    # Specification:
    # Inputs:
    # - password: expected to be a string containing the password to validate.
    #
    # Edge cases:
    # - None, empty strings, and very short strings should be rejected.
    # - Passwords containing only one character type should be rejected.
    # - Passwords with whitespace should be rejected.
    #
    # Failure modes:
    # - If password is not a string, return False.
    # - If password does not meet all strength rules, return False.
    #
    # Strength rules:
    # - At least 8 characters long
    # - Contains at least one lowercase letter
    # - Contains at least one uppercase letter
    # - Contains at least one digit
    # - Contains at least one special character
    # - Contains no whitespace

    if not isinstance(password, str):
        return False

    if len(password) < 8:
        return False

    has_lower = False
    has_upper = False
    has_digit = False
    has_special = False

    for char in password:
        if char.isspace():
            return False
        if char.islower():
            has_lower = True
        elif char.isupper():
            has_upper = True
        elif char.isdigit():
            has_digit = True
        else:
            has_special = True

    return has_lower and has_upper and has_digit and has_special
