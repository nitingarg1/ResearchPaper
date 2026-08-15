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
    - Contains no whitespace

    Args:
        password (str): The password to check.

    Returns:
        tuple: (bool, list) where bool indicates if the password is strong,
               and list contains messages for any failed criteria.
    """
    if not isinstance(password, str):
        return False, ["Password must be a string."]

    failures = []

    if len(password) < 8:
        failures.append("Password must be at least 8 characters long.")

    if not re.search(r"[A-Z]", password):
        failures.append("Password must contain at least one uppercase letter.")

    if not re.search(r"[a-z]", password):
        failures.append("Password must contain at least one lowercase letter.")

    if not re.search(r"\d", password):
        failures.append("Password must contain at least one digit.")

    if not re.search(r"[!@#$%^&*()\-_=+\[\]{};:'\",.<>/?\\|`~]", password):
        failures.append("Password must contain at least one special character.")

    if re.search(r"\s", password):
        failures.append("Password must not contain whitespace.")

    return (len(failures) == 0), failures


if __name__ == "__main__":
    test_passwords = [
        "weak",
        "NoDigits!",
        "nouppercase1!",
        "NOLOWERCASE1!",
        "NoSpecial123",
        "Strong@Pass1",
        "Has Space1!",
    ]

    for pwd in test_passwords:
        strong, reasons = is_strong_password(pwd)
        status = "STRONG" if strong else "WEAK"
        print(f"{pwd!r}: {status}")
        for reason in reasons:
            print(f"    - {reason}")
