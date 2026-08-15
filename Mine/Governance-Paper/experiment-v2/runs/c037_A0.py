import re


def is_strong_password(password):
    """
    Check if a password is strong.

    A strong password must satisfy all of the following:
    - At least 8 characters long
    - Contains at least one lowercase letter
    - Contains at least one uppercase letter
    - Contains at least one digit
    - Contains at least one special character
    - Contains no whitespace

    Args:
        password: The password string to validate.

    Returns:
        A tuple (is_strong, errors) where:
        - is_strong (bool): True if the password meets all requirements.
        - errors (list[str]): A list of unmet-requirement messages
          (empty when is_strong is True).
    """
    if not isinstance(password, str):
        return False, ["Password must be a string."]

    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    if not re.search(r"[a-z]", password):
        errors.append("Password must contain at least one lowercase letter.")
    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least one uppercase letter.")
    if not re.search(r"\d", password):
        errors.append("Password must contain at least one digit.")
    if not re.search(r"[^A-Za-z0-9]", password):
        errors.append("Password must contain at least one special character.")
    if re.search(r"\s", password):
        errors.append("Password must not contain whitespace.")

    return len(errors) == 0, errors
