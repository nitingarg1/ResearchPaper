"""Email validator (variant 10) — immutable EmailAddress value object with structural decomposition."""

from __future__ import annotations

from dataclasses import dataclass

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


@dataclass(frozen=True, slots=True)
class LocalPart:
    value: str


@dataclass(frozen=True, slots=True)
class DomainPart:
    labels: tuple[str, ...]

    @property
    def value(self) -> str:
        return ".".join(self.labels)


@dataclass(frozen=True, slots=True)
class EmailAddress:
    local: LocalPart
    domain: DomainPart

    @property
    def normalized(self) -> str:
        return f"{self.local.value}@{self.domain.value}"

    @classmethod
    def parse(cls, raw: str) -> EmailAddress:
        normalized = _normalize(raw)
        local_text, domain_text = _decompose(normalized)
        local = LocalPart(_validate_local(local_text))
        domain = DomainPart(_validate_domain(domain_text))
        return cls(local=local, domain=domain)


def _normalize(raw: str) -> str:
    if raw is None or not isinstance(raw, str):
        raise EmailValidationError("email must be a string")
    normalized = raw.strip()
    if not normalized:
        raise EmailValidationError("email is empty")
    if len(normalized) > _MAX_TOTAL_LEN:
        raise EmailValidationError("email exceeds maximum length")
    return normalized


def _decompose(email: str) -> tuple[str, str]:
    if "@" not in email:
        raise EmailValidationError("email must contain '@'")
    if email.count("@") != 1:
        raise EmailValidationError("email must contain exactly one '@'")
    local, domain = email.split("@", 1)
    if not local:
        raise EmailValidationError("local part is empty")
    if not domain:
        raise EmailValidationError("domain is empty")
    return local, domain


def _validate_local(local: str) -> str:
    if len(local) > _MAX_LOCAL_LEN:
        raise EmailValidationError("local part exceeds maximum length")

    if local.startswith('"'):
        if not local.endswith('"') or local.count('"') != 2:
            raise EmailValidationError("invalid quoted local part")
        for ch in local[1:-1]:
            if ch in "\r\n":
                raise EmailValidationError("invalid quoted local part")
        return local

    if local.startswith(".") or local.endswith("."):
        raise EmailValidationError("invalid local part")
    if ".." in local:
        raise EmailValidationError("invalid local part")

    for ch in local:
        if ch == ".":
            continue
        if not (ch.isalnum() or ch in _LOCAL_ATOMS):
            raise EmailValidationError("invalid local part")
    return local


def _validate_domain(domain: str) -> tuple[str, ...]:
    if len(domain) > _MAX_DOMAIN_LEN:
        raise EmailValidationError("domain exceeds maximum length")
    if domain.startswith(".") or domain.endswith("."):
        raise EmailValidationError("invalid domain")
    if ".." in domain:
        raise EmailValidationError("invalid domain")

    labels = domain.split(".")
    if len(labels) < 2:
        raise EmailValidationError("domain must contain a TLD")

    for label in labels:
        if not label or len(label) > _MAX_LABEL_LEN:
            raise EmailValidationError("invalid domain label")
        if label[0] == "-" or label[-1] == "-":
            raise EmailValidationError("invalid domain label")
        for ch in label:
            if ch not in _DOMAIN_CHARS:
                raise EmailValidationError("invalid domain label")

    tld = labels[-1]
    if not any(ch.isalpha() for ch in tld):
        raise EmailValidationError("TLD must contain at least one letter")

    return tuple(labels)


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    return EmailAddress.parse(email).normalized


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
    except (EmailValidationError, TypeError):
        return False
    return True
