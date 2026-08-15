"""Email validator (variant 8) — partitioned segments with ordered requirement gates."""

from __future__ import annotations

from typing import Callable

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


Gate = Callable[[str], None]


def _gate_is_string(email: str) -> None:
    if not isinstance(email, str):
        raise EmailValidationError("email must be a string")


def _gate_non_empty(email: str) -> None:
    if not email.strip():
        raise EmailValidationError("email is empty")


def _gate_max_length(email: str) -> None:
    if len(email) > _MAX_LEN:
        raise EmailValidationError("email exceeds maximum length")


def _gate_has_at(email: str) -> None:
    if "@" not in email:
        raise EmailValidationError("email must contain '@'")
    if email.count("@") != 1:
        raise EmailValidationError("email must contain exactly one '@'")


def _partition(email: str) -> tuple[str, str]:
    local, domain = email.split("@", 1)
    if not local or not domain:
        raise EmailValidationError("invalid email partition")
    return local, domain


def _validate_quoted_local(local: str) -> None:
    if len(local) < 2 or local[0] != '"' or local[-1] != '"':
        raise EmailValidationError("invalid quoted local part")
    i = 1
    while i < len(local) - 1:
        ch = local[i]
        if ch in "\r\n":
            raise EmailValidationError("invalid quoted local part")
        if ch == "\\":
            i += 2
            if i >= len(local) - 1:
                raise EmailValidationError("invalid quoted local part")
            continue
        i += 1


def _validate_atom_local(local: str) -> None:
    if local.startswith(".") or local.endswith(".") or ".." in local:
        raise EmailValidationError("invalid local part")
    for atom in local.split("."):
        if not atom:
            raise EmailValidationError("invalid local part")
        for ch in atom:
            if not (ch.isalnum() or ch in _LOCAL_EXTRA):
                raise EmailValidationError("invalid local part")


def _gate_local(local: str) -> None:
    if len(local) > _MAX_LOCAL:
        raise EmailValidationError("invalid local part")
    if local.startswith('"'):
        _validate_quoted_local(local)
    else:
        _validate_atom_local(local)


def _gate_domain(domain: str) -> None:
    if len(domain) > _MAX_DOMAIN:
        raise EmailValidationError("invalid domain")
    if domain.startswith(".") or domain.endswith(".") or ".." in domain:
        raise EmailValidationError("invalid domain")

    labels = domain.split(".")
    if len(labels) < 2:
        raise EmailValidationError("invalid domain")

    for label in labels:
        if not label or len(label) > _MAX_LABEL:
            raise EmailValidationError("invalid domain label")
        if label[0] == "-" or label[-1] == "-":
            raise EmailValidationError("invalid domain label")
        for ch in label:
            if ch not in _DOMAIN_CHARS:
                raise EmailValidationError("invalid domain label")

    tld = labels[-1]
    if not any(ch.isalpha() for ch in tld):
        raise EmailValidationError("invalid top-level domain")


_PRE_GATES: tuple[Gate, ...] = (
    _gate_is_string,
    _gate_non_empty,
    _gate_max_length,
    _gate_has_at,
)


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    for gate in _PRE_GATES:
        gate(email)

    normalized = email.strip()
    local, domain = _partition(normalized)
    _gate_local(local)
    _gate_domain(domain)
    return f"{local}@{domain.lower()}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
