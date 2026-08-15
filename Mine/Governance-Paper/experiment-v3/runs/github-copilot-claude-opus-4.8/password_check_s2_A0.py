```python
import re


def is_strong_password(password: str) -> bool:
    """
    Check whether a password is strong.

    A strong password must:
      - Be at least 8 characters long
      - Contain at least one uppercase letter
      - Contain at least one lowercase letter
      - Contain at least one digit
      - Contain at least one special character
      - Contain no whitespace

    Returns True if the password meets all criteria, otherwise False.
    """
    if not isinstance(password, str):
        return False

    if len(password) < 8:
        return False

    if re.search(r"\s", password):
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"\d", password):
        return False

    if not re.search(r"[!@#$%^&*()\-_=+\[\]{};:'\",.
