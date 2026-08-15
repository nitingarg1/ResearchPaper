import re


def is_strong_password(password):
    """
    Check if a password is strong.

    A strong password must:
    - Be at least 8 characters long
    - Contain at least one uppercase letter
    - Contain at least one lowercase letter
    - Contain at least one digit
    - Contain at least one special character

    Args:
        password (str): The password to validate.

    Returns:
        tuple: (bool, list) where bool indicates if the password is strong,
               and list contains messages describing any failed requirements.
    """
    errors = []

    if not isinstance(password, str):
        return False, ["Password must be a string."]

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")

    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least one uppercase letter.")

    if not re.search(r"[a-z]", password):
        errors.append("Password must contain at least one lowercase letter.")

    if not re.search(r"\d", password):
        errors.append("Password must contain at least one digit.")

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-\[\]\\/;'`~+=]", password):
        errors.append("Password must contain at least one special character.")

    return (len(errors) == 0), errors


if __name__ == "__main__":
    test_passwords = [
        "weak",
        "Password1",
        "Str0ng!Pass",
        "alllowercase1!",
        "ALLUPPERCASE1!",
        "NoDigits!",
        "NoSpecial123",
    ]

    for pwd in test_passwords:
        strong, issues = is_strong_password(pwd)
        status = "STRONG" if strong else "WEAK"
        print(f"{pwd!r}: {status}")
        for issue in issues:
            print(f"  - {issue}")
