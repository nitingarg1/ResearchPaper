"""Email validator (variant 3) — parser-based checks without regex."""

from __future__ import annotations

from dataclasses import dataclass

_MAX_TOTAL_LEN = 254
_MAX_LOCAL_LEN = 64
_MAX_DOMAIN_LEN = 255
_MAX_LABEL_LEN = 63

_LOCAL_ATOMS = set("!#$%&'*+-/=?^_`{|}~")
_DOMAIN_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
)


@dataclass(frozen=True)
class EmailValidationError(ValueError):
    message: str

    def __str__(self) -> str:
        return self.message


def _is_atext(ch: str) -> bool:
    return ch.isalnum() or ch in _LOCAL_ATOMS


def _parse_local(local: str) -> None:
    if not local or len(local) > _MAX_LOCAL_LEN:
        raise EmailValidationError("invalid local part")
    if local.startswith(".") or local.endswith("."):
        raise EmailValidationError("invalid local part")
    if ".." in local:
        raise EmailValidationError("invalid local part")

    if local.startswith('"'):
        if not local.endswith('"') or local.count('"') != 2:
            raise EmailValidationError("invalid quoted local part")
        for ch in local[1:-1]:
            if ch in "\r\n":
                raise EmailValidationError("invalid quoted local part")
        return

    for ch in local:
        if ch == ".":
            continue
        if not _is_atext(ch):
            raise EmailValidationError("invalid local part")


def _parse_label(label: str) -> None:
    if not label or len(label) > _MAX_LABEL_LEN:
        raise EmailValidationError("invalid domain label")
    if label[0] == "-" or label[-1] == "-":
        raise EmailValidationError("invalid domain label")
    if not all(ch in _DOMAIN_CHARS for ch in label):
        raise EmailValidationError("invalid domain label")


def _parse_domain(domain: str) -> str:
    if not domain or len(domain) > _MAX_DOMAIN_LEN:
        raise EmailValidationError("invalid domain")
    if domain.endswith("."):
        domain = domain[:-1]
    if not domain:
        raise EmailValidationError("invalid domain")

    labels = domain.split(".")
    if len(labels) < 2:
        raise EmailValidationError("invalid domain")

    tld = labels[-1]
    if not tld.isalpha() or len(tld) < 2:
        raise EmailValidationError("invalid top-level domain")

    for label in labels:
        _parse_label(label)

    return ".".join(label.lower() for label in labels)


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    if email is None:
        raise EmailValidationError("email must be a string")
    if not isinstance(email, str):
        raise EmailValidationError("email must be a string")

    normalized = email.strip()
    if not normalized:
        raise EmailValidationError("email is empty")
    if len(normalized) > _MAX_TOTAL_LEN:
        raise EmailValidationError("email exceeds maximum length")
    if "@" not in normalized:
        raise EmailValidationError("email must contain '@'")
    if normalized.count("@") != 1:
        raise EmailValidationError("email must contain exactly one '@'")

    local, domain = normalized.rsplit("@", 1)
    _parse_local(local)
    domain = _parse_domain(domain)
    return f"{local}@{domain}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
