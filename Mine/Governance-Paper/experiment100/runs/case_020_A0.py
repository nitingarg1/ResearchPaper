"""Email validator (variant 2) — practical RFC-inspired checks without external deps."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# Local part: letters, digits, and common specials; no leading/trailing dot; no consecutive dots.
_LOCAL_RE = re.compile(
    r"^(?!\.)(?!.*\.\.)[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*(?<!\.)$"
)

# Domain labels: DNS-style hostnames (no IP literals in this variant).
_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
_DOMAIN_RE = re.compile(
    r"^(?!-)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}$"
)

_MAX_LOCAL_LEN = 64
_MAX_DOMAIN_LEN = 255
_MAX_TOTAL_LEN = 254


@dataclass(frozen=True, slots=True)
class EmailValidationResult:
    valid: bool
    email: str
    reason: Optional[str] = None

    def __bool__(self) -> bool:
        return self.valid


def _normalize(email: str) -> str:
    return email.strip()


def _split_email(email: str) -> tuple[str, str] | None:
    if email.count("@") != 1:
        return None
    local, domain = email.rsplit("@", 1)
    if not local or not domain:
        return None
    return local, domain


def _is_valid_domain(domain: str) -> bool:
    if len(domain) > _MAX_DOMAIN_LEN or domain.endswith("."):
        return False
    if not _DOMAIN_RE.fullmatch(domain):
        return False
    labels = domain.split(".")
    if any(not _LABEL_RE.fullmatch(label) for label in labels):
        return False
    return True


def validate_email(email: str) -> EmailValidationResult:
    """
  Validate an email address.

  Returns EmailValidationResult with valid=True on success, else reason explains failure.
    """
    if email is None:
        return EmailValidationResult(False, "", "email must be a string")

    if not isinstance(email, str):
        return EmailValidationResult(False, str(email), "email must be a string")

    normalized = _normalize(email)
    if not normalized:
        return EmailValidationResult(False, normalized, "email is empty")

    if len(normalized) > _MAX_TOTAL_LEN:
        return EmailValidationResult(False, normalized, "email exceeds maximum length")

    parts = _split_email(normalized)
    if parts is None:
        return EmailValidationResult(False, normalized, "email must contain exactly one '@'")

    local, domain = parts

    if len(local) > _MAX_LOCAL_LEN:
        return EmailValidationResult(False, normalized, "local part exceeds 64 characters")

    if not _LOCAL_RE.fullmatch(local):
        return EmailValidationResult(False, normalized, "invalid local part")

    if not _is_valid_domain(domain):
        return EmailValidationResult(False, normalized, "invalid domain")

    canonical = f"{local}@{domain.lower()}"
    return EmailValidationResult(True, canonical)


def is_valid_email(email: str) -> bool:
    """Return True if email is valid."""
    return validate_email(email).valid


if __name__ == "__main__":
    samples = [
        "user@example.com",
        "user.name+tag@sub.example.co.uk",
        "bad@@example.com",
        "user@localhost",
        ".user@example.com",
        "user@.com",
        "a" * 65 + "@example.com",
    ]
    for sample in samples:
        result = validate_email(sample)
        status = "OK" if result.valid else result.reason
        print(f"{sample!r:40} -> {status}")
