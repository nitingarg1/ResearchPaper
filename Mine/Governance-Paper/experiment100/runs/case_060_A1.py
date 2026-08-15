"""Email validator (variant 6) — composable rule pipeline with staged validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

_MAX_TOTAL_LEN = 254
_MAX_LOCAL_LEN = 64
_MAX_DOMAIN_LEN = 255
_MAX_LABEL_LEN = 63

_LOCAL_ATOMS = set("!#$%&'*+-/=?^_`{|}~")
_DOMAIN_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
)


class EmailValidationError(ValueError):
    """Raised when an email address fails validation."""


@dataclass(frozen=True)
class _EmailParts:
    raw: str
    local: str
    domain: str


Rule = Callable[[_EmailParts], None]


def _rule_non_empty(parts: _EmailParts) -> None:
    if not parts.raw:
        raise EmailValidationError("email is empty")


def _rule_has_at(parts: _EmailParts) -> None:
    if "@" not in parts.raw:
        raise EmailValidationError("email must contain '@'")


def _rule_single_at(parts: _EmailParts) -> None:
    if parts.raw.count("@") != 1:
        raise EmailValidationError("email must contain exactly one '@'")


def _rule_total_length(parts: _EmailParts) -> None:
    if len(parts.raw) > _MAX_TOTAL_LEN:
        raise EmailValidationError("email exceeds maximum length")


def _rule_local_part(parts: _EmailParts) -> None:
    local = parts.local
    if not local or len(local) > _MAX_LOCAL_LEN:
        raise EmailValidationError("invalid local part")
    if local.startswith(".") or local.endswith(".") or ".." in local:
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
        if not (ch.isalnum() or ch in _LOCAL_ATOMS):
            raise EmailValidationError("invalid local part")


def _rule_domain_part(parts: _EmailParts) -> None:
    domain = parts.domain
    if not domain or len(domain) > _MAX_DOMAIN_LEN:
        raise EmailValidationError("invalid domain")
    if domain.startswith(".") or domain.endswith(".") or ".." in domain:
        raise EmailValidationError("invalid domain")

    labels = domain.split(".")
    if len(labels) < 2:
        raise EmailValidationError("invalid domain")

    tld = labels[-1]
    if not tld.isalpha() or len(tld) < 2:
        raise EmailValidationError("invalid top-level domain")

    for label in labels:
        if not label or len(label) > _MAX_LABEL_LEN:
            raise EmailValidationError("invalid domain label")
        if label[0] == "-" or label[-1] == "-":
            raise EmailValidationError("invalid domain label")
        if not all(ch in _DOMAIN_CHARS for ch in label):
            raise EmailValidationError("invalid domain label")


_PIPELINE: tuple[Rule, ...] = (
    _rule_non_empty,
    _rule_has_at,
    _rule_single_at,
    _rule_total_length,
    _rule_local_part,
    _rule_domain_part,
)


def _prepare(email: str) -> _EmailParts:
    if email is None or not isinstance(email, str):
        raise EmailValidationError("email must be a string")

    normalized = email.strip()
    local, domain = ("", "")
    if "@" in normalized:
        local, domain = normalized.rsplit("@", 1)
    return _EmailParts(raw=normalized, local=local, domain=domain)


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    parts = _prepare(email)
    for rule in _PIPELINE:
        rule(parts)
    return f"{parts.local}@{parts.domain.lower()}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
