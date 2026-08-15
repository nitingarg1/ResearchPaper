"""Email validator (variant 8) — staged validation pipeline with explicit rule stages."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

_MAX_TOTAL_LEN = 254
_MAX_LOCAL_LEN = 64
_MAX_DOMAIN_LEN = 255
_MAX_LABEL_LEN = 63

_LOCAL_ATOMS = frozenset("!#$%&'*+-/=?^_`{|}~")
_DOMAIN_CHARS = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
)


class EmailValidationError(ValueError):
    """Raised when an email address fails validation."""


@dataclass(frozen=True)
class _EmailParts:
    local: str
    domain: str


Stage = Callable[[str], _EmailParts]


def _stage_normalize(email: str) -> _EmailParts:
    if email is None or not isinstance(email, str):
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
    local, domain = normalized.split("@", 1)
    if not local:
        raise EmailValidationError("local part is empty")
    if not domain:
        raise EmailValidationError("domain is empty")
    return _EmailParts(local=local, domain=domain)


def _validate_quoted_local(local: str) -> None:
    if local[0] != '"' or local[-1] != '"':
        raise EmailValidationError("invalid quoted local part")
    i = 1
    while i < len(local) - 1:
        ch = local[i]
        if ch in "\r\n":
            raise EmailValidationError("invalid quoted local part")
        if ch == "\\":
            i += 2
            if i > len(local) - 1:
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
            if not (ch.isalnum() or ch in _LOCAL_ATOMS):
                raise EmailValidationError("invalid local part")


def _stage_local(parts: _EmailParts) -> _EmailParts:
    local = parts.local
    if len(local) > _MAX_LOCAL_LEN:
        raise EmailValidationError("local part exceeds 64 characters")
    if local.startswith('"'):
        _validate_quoted_local(local)
    else:
        _validate_atom_local(local)
    return parts


def _validate_label(label: str) -> None:
    if not label or len(label) > _MAX_LABEL_LEN:
        raise EmailValidationError("invalid domain label")
    if label[0] == "-" or label[-1] == "-":
        raise EmailValidationError("invalid domain label")
    for ch in label:
        if ch not in _DOMAIN_CHARS:
            raise EmailValidationError("invalid domain label")


def _stage_domain(parts: _EmailParts) -> _EmailParts:
    domain = parts.domain
    if len(domain) > _MAX_DOMAIN_LEN:
        raise EmailValidationError("domain exceeds 255 characters")
    if domain.startswith(".") or domain.endswith(".") or ".." in domain:
        raise EmailValidationError("invalid domain")
    labels = domain.split(".")
    if len(labels) < 2:
        raise EmailValidationError("invalid domain")
    for label in labels:
        _validate_label(label)
    if not any(ch.isalpha() for ch in labels[-1]):
        raise EmailValidationError("invalid top-level domain")
    return _EmailParts(local=parts.local, domain=domain.lower())


_STAGES: tuple[Stage, ...] = (_stage_normalize, _stage_local, _stage_domain)


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    parts = email  # type: ignore[assignment]
    for stage in _STAGES:
        parts = stage(parts)  # type: ignore[arg-type]
    return f"{parts.local}@{parts.domain}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
