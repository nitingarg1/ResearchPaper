import re

_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@"
    r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
)


def is_valid_email(email: str) -> bool:
    """Return True if email matches a practical RFC 5322-style pattern."""
    if not isinstance(email, str):
        return False
    email = email.strip()
    if not email or len(email) > 254:
        return False
    local, _, domain = email.partition("@")
    if not local or not domain or len(local) > 64:
        return False
    return _EMAIL_RE.fullmatch(email) is not None


def validate_email(email: str) -> str:
    """Return the normalized email or raise ValueError."""
    if not is_valid_email(email):
        raise ValueError(f"Invalid email address: {email!r}")
    return email.strip()
