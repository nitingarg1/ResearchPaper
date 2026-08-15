"""Email validator (variant 10) — short-circuit predicate chain with normalized output."""

from __future__ import annotations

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


Check = Callable[[str, str, str, str], None]


def _fail(message: str) -> None:
    raise EmailValidationError(message)


def _check_string(email: str, _norm: str, _local: str, _domain: str) -> None:
    if email is None or not isinstance(email, str):
        _fail("email must be a string")


def _check_non_empty(email: str, norm: str, _local: str, _domain: str) -> None:
    if not norm:
        _fail("email is empty")


def _check_length(email: str, norm: str, _local: str, _domain: str) -> None:
    if len(norm) > _MAX_TOTAL_LEN:
        _fail("email exceeds maximum length")


def _check_at_sign(email: str, norm: str, _local: str, _domain: str) -> None:
    if "@" not in norm:
        _fail("email must contain '@'")
    if norm.count("@") != 1:
        _fail("email must contain exactly one '@'")


def _check_parts(email: str, norm: str, local: str, domain: str) -> None:
    if not local:
        _fail("local part is empty")
    if not domain:
        _fail("domain is empty")


def _validate_quoted_local(local: str) -> None:
    if len(local) < 2 or local[0] != '"' or local[-1] != '"':
        _fail("invalid quoted local part")
    i = 1
    while i < len(local) - 1:
        ch = local[i]
        if ch in "\r\n":
            _fail("invalid quoted local part")
        if ch == "\\":
            i += 2
            if i > len(local) - 1:
                _fail("invalid quoted local part")
            continue
        i += 1


def _validate_atom_local(local: str) -> None:
    if local.startswith(".") or local.endswith(".") or ".." in local:
        _fail("invalid local part")
    for atom in local.split("."):
        if not atom:
            _fail("invalid local part")
        for ch in atom:
            if not (ch.isalnum() or ch in _LOCAL_ATOMS):
                _fail("invalid local part")


def _check_local(email: str, norm: str, local: str, domain: str) -> None:
    if len(local) > _MAX_LOCAL_LEN:
        _fail("local part exceeds 64 characters")
    if local.startswith('"'):
        _validate_quoted_local(local)
    else:
        _validate_atom_local(local)


def _check_domain(email: str, norm: str, local: str, domain: str) -> None:
    if len(domain) > _MAX_DOMAIN_LEN:
        _fail("domain exceeds 255 characters")
    if domain.startswith(".") or domain.endswith(".") or ".." in domain:
        _fail("invalid domain")

    labels = domain.split(".")
    if len(labels) < 2:
        _fail("invalid domain")

    for label in labels:
        if not label or len(label) > _MAX_LABEL_LEN:
            _fail("invalid domain label")
        if label[0] == "-" or label[-1] == "-":
            _fail("invalid domain label")
        for ch in label:
            if ch not in _DOMAIN_CHARS:
                _fail("invalid domain label")

    if not any(ch.isalpha() for ch in labels[-1]):
        _fail("invalid top-level domain")


_CHECKS: tuple[Check, ...] = (
    _check_string,
    _check_non_empty,
    _check_length,
    _check_at_sign,
    _check_parts,
    _check_local,
    _check_domain,
)


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    norm = email.strip() if isinstance(email, str) else ""
    local, _, domain = norm.partition("@")
    domain = domain.lower()

    for check in _CHECKS:
        check(email, norm, local, domain)

    return f"{local}@{domain}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
