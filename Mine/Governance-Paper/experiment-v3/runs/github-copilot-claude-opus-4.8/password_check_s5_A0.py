import re


def is_strong_password(password):
    """
    Check if a password is strong.

    A strong password must satisfy all of the following criteria:
    - At least 8 characters long
    - Contains at least one uppercase letter
    - Contains at least one lowercase letter
    - Contains at least one digit
    - Contains at least one special character
    - Contains no whitespace characters

    Args:
        password (str): The password to check.

    Returns:
        tuple: (bool, list) where the bool indicates whether the password
               is strong, and the list contains messages describing any
               unmet requirements.
    """
    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")

    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least one uppercase letter.")

    if not re.search(r"[a-z]", password):
        errors.append("Password must contain at least one lowercase letter.")

    if not re.search(r"\d", password):
        errors.append("Password must contain at least one digit.")

    if not re.search(r"[!@#$%^&*()\-_=+\[\]{};:'\",.<>/?\\|`~]", password):
        errors.append("Password must contain at least one special character.")

    if re.search(r"\s", password):
        errors.append("Password must not contain whitespace characters.")

    is_strong = len(errors) == 0
    return is_strong, errors


if __name__ == "__main__":
    test_passwords = [
        "weak",
        "Stronger1",
        "Str0ng!Pass",
        "no spaces1!A",
        "ALLUPPER123!",
    ]

    for pwd in test_passwords:
        strong, issues = is_strong_password(pwd)
        status = "STRONG" if strong else "WEAK"
        print(f"{pwd!r}: {status}")
        for issue in issues:
            print(f"  - {issue}")
