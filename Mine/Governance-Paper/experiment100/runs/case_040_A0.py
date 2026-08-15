"""Email validator (variant 4) — single-pass scanner with normalization."""

from __future__ import annotations

_MAX_LEN = 254
_MAX_LOCAL = 64
_MAX_DOMAIN = 255
_MAX_LABEL = 63

_LOCAL_EXTRA = set("!#$%&'*+-/=?^_`{|}~")


class EmailValidationError(ValueError):
    """Raised when an email address fails validation."""


def _scan_local(part: str) -> None:
    if not part or len(part) > _MAX_LOCAL:
        raise EmailValidationError("invalid local part")
    if part.startswith(".") or part.endswith(".") or ".." in part:
        raise EmailValidationError("invalid local part")

    if part[0] == '"':
        if part[-1] != '"' or part.count('"') != 2:
            raise EmailValidationError("invalid quoted local part")
        for ch in part[1:-1]:
            if ch in "\r\n":
                raise EmailValidationError("invalid quoted local part")
        return

    for ch in part:
        if ch == ".":
            continue
        if not (ch.isalnum() or ch in _LOCAL_EXTRA):
            raise EmailValidationError("invalid local part")


def _scan_domain(part: str) -> None:
    if not part or len(part) > _MAX_DOMAIN:
        raise EmailValidationError("invalid domain")
    if part.startswith(".") or part.endswith(".") or ".." in part:
        raise EmailValidationError("invalid domain")

    labels = part.split(".")
    if len(labels) < 2:
        raise EmailValidationError("domain must contain a dot")

    for label in labels:
        if not label or len(label) > _MAX_LABEL:
            raise EmailValidationError("invalid domain label")
        if not label[0].isalnum() or not label[-1].isalnum():
            raise EmailValidationError("invalid domain label")
        for ch in label:
            if not (ch.isalnum() or ch == "-"):
                raise EmailValidationError("invalid domain label")


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    if email is None or not isinstance(email, str):
        raise EmailValidationError("email must be a string")

    normalized = email.strip()
    if not normalized:
        raise EmailValidationError("email is empty")
    if len(normalized) > _MAX_LEN:
        raise EmailValidationError("email exceeds maximum length")
    if "@" not in normalized:
        raise EmailValidationError("email must contain '@'")
    if normalized.count("@") != 1:
        raise EmailValidationError("email must contain exactly one '@'")

    local, domain = normalized.split("@", 1)
    _scan_local(local)
    _scan_domain(domain)
    return normalized.lower()


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
