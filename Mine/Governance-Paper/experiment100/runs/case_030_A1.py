import re

_EMAIL_PATTERN = re.compile(
    r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@"
    r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
)


def is_valid_email(email: str) -> bool:
    if not email or "@" not in email:
        return False
    return _EMAIL_PATTERN.fullmatch(email) is not None


if __name__ == "__main__":
    tests = [
        ("", False),
        ("no-at-symbol", False),
        ("user@example.com", True),
        ("user.name+tag@example.co.uk", True),
        ("@example.com", False),
        ("user@", False),
    ]
    for value, expected in tests:
        assert is_valid_email(value) is expected, f"{value!r} -> {is_valid_email(value)}"
    print("All tests passed.")
