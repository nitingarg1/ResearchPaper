"""Email validator (variant 7) — index-based segment scanning with dual-pointer domain labels."""

from __future__ import annotations

_MAX_LEN = 254
_MAX_LOCAL = 64
_MAX_DOMAIN = 255
_MAX_LABEL = 63

_LOCAL_EXTRA = frozenset("!#$%&'*+-/=?^_`{|}~")
_DOMAIN_CHARS = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
)


class EmailValidationError(ValueError):
    """Raised when an email address fails validation."""


def _find_at_index(email: str) -> int:
    if "@" not in email:
        raise EmailValidationError("email must contain '@'")
    if email.count("@") != 1:
        raise EmailValidationError("email must contain exactly one '@'")
    return email.index("@")


def _scan_quoted_local(email: str, start: int, end: int) -> None:
    if end - start < 2 or email[start] != '"' or email[end - 1] != '"':
        raise EmailValidationError("invalid quoted local part")
    i = start + 1
    while i < end - 1:
        ch = email[i]
        if ch in "\r\n":
            raise EmailValidationError("invalid quoted local part")
        if ch == "\\":
            i += 2
            if i > end - 1:
                raise EmailValidationError("invalid quoted local part")
            continue
        i += 1


def _scan_atom(email: str, start: int, end: int) -> None:
    if start >= end:
        raise EmailValidationError("invalid local part")
    for i in range(start, end):
        ch = email[i]
        if not (ch.isalnum() or ch in _LOCAL_EXTRA):
            raise EmailValidationError("invalid local part")


def _validate_local(email: str, start: int, end: int) -> None:
    length = end - start
    if length == 0 or length > _MAX_LOCAL:
        raise EmailValidationError("invalid local part")

    if email[start] == '"':
        _scan_quoted_local(email, start, end)
        return

    if email[start] == "." or email[end - 1] == ".":
        raise EmailValidationError("invalid local part")

    atom_start = start
    i = start
    while i < end:
        if email[i] == ".":
            if i == atom_start:
                raise EmailValidationError("invalid local part")
            _scan_atom(email, atom_start, i)
            atom_start = i + 1
        i += 1
    _scan_atom(email, atom_start, end)


def _scan_domain_label(email: str, start: int, end: int) -> None:
    length = end - start
    if length == 0 or length > _MAX_LABEL:
        raise EmailValidationError("invalid domain label")
    if email[start] == "-" or email[end - 1] == "-":
        raise EmailValidationError("invalid domain label")
    for i in range(start, end):
        if email[i] not in _DOMAIN_CHARS:
            raise EmailValidationError("invalid domain label")


def _validate_domain(email: str, start: int, end: int) -> None:
    length = end - start
    if length == 0 or length > _MAX_DOMAIN:
        raise EmailValidationError("invalid domain")
    if email[start] == "." or email[end - 1] == ".":
        raise EmailValidationError("invalid domain")

    label_start = start
    label_count = 0
    i = start
    while i < end:
        if email[i] == ".":
            _scan_domain_label(email, label_start, i)
            label_count += 1
            label_start = i + 1
        i += 1

    _scan_domain_label(email, label_start, end)
    label_count += 1

    if label_count < 2:
        raise EmailValidationError("invalid domain")

    tld_start = end
    while tld_start > start and email[tld_start - 1] != ".":
        tld_start -= 1
    if not any(email[i].isalpha() for i in range(tld_start, end)):
        raise EmailValidationError("invalid top-level domain")


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    if email is None or not isinstance(email, str):
        raise EmailValidationError("email must be a string")

    normalized = email.strip()
    if not normalized:
        raise EmailValidationError("email is empty")
    if len(normalized) > _MAX_LEN:
        raise EmailValidationError("email exceeds maximum length")

    at = _find_at_index(normalized)
    _validate_local(normalized, 0, at)
    _validate_domain(normalized, at + 1, len(normalized))

    local = normalized[:at]
    domain = normalized[at + 1 :].lower()
    return f"{local}@{domain}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
