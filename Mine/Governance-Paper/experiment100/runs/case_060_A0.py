"""Email validator (variant 6) — recursive-descent parser with AST validation."""

from __future__ import annotations

from dataclasses import dataclass

_MAX_LEN = 254
_MAX_LOCAL = 64
_MAX_DOMAIN = 255
_MAX_LABEL = 63

_LOCAL_ATOMS = set("!#$%&'*+-/=?^_`{|}~")
_DOMAIN_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-")


class EmailValidationError(ValueError):
    """Raised when an email address fails validation."""


@dataclass(frozen=True)
class EmailAddress:
    local: str
    domain: str

    @property
    def normalized(self) -> str:
        return f"{self.local}@{self.domain.lower()}"


class _Parser:
    def __init__(self, text: str) -> None:
        self._text = text
        self._pos = 0
        self._len = len(text)

    def _peek(self) -> str | None:
        return self._text[self._pos] if self._pos < self._len else None

    def _advance(self) -> str | None:
        if self._pos >= self._len:
            return None
        ch = self._text[self._pos]
        self._pos += 1
        return ch

    def _expect_end(self) -> None:
        if self._pos != self._len:
            raise EmailValidationError("unexpected trailing characters")

    def parse(self) -> EmailAddress:
        at_index = self._text.find("@")
        if at_index == -1:
            raise EmailValidationError("email must contain '@'")
        if self._text.count("@") != 1:
            raise EmailValidationError("email must contain exactly one '@'")

        local = self._parse_local(self._text[:at_index])
        self._pos = at_index + 1
        domain = self._parse_domain(self._text[at_index + 1 :])
        self._expect_end()
        return EmailAddress(local=local, domain=domain)

    def _parse_local(self, part: str) -> str:
        if not part or len(part) > _MAX_LOCAL:
            raise EmailValidationError("invalid local part")

        if part[0] == '"':
            return self._parse_quoted_local(part)

        if part.startswith(".") or part.endswith(".") or ".." in part:
            raise EmailValidationError("invalid local part")

        for atom in part.split("."):
            if not atom:
                raise EmailValidationError("invalid local part")
            for ch in atom:
                if not (ch.isalnum() or ch in _LOCAL_ATOMS):
                    raise EmailValidationError("invalid local part")
        return part

    def _parse_quoted_local(self, part: str) -> str:
        if len(part) < 2 or part[-1] != '"':
            raise EmailValidationError("invalid quoted local part")
        for ch in part[1:-1]:
            if ch in "\r\n":
                raise EmailValidationError("invalid quoted local part")
        return part

    def _parse_domain(self, part: str) -> str:
        if not part or len(part) > _MAX_DOMAIN:
            raise EmailValidationError("invalid domain")
        if part.startswith(".") or part.endswith(".") or ".." in part:
            raise EmailValidationError("invalid domain")

        labels = part.split(".")
        if len(labels) < 2:
            raise EmailValidationError("invalid domain")

        for label in labels:
            if not label or len(label) > _MAX_LABEL:
                raise EmailValidationError("invalid domain label")
            if label.startswith("-") or label.endswith("-"):
                raise EmailValidationError("invalid domain label")
            for ch in label:
                if ch not in _DOMAIN_CHARS:
                    raise EmailValidationError("invalid domain label")

        tld = labels[-1]
        if not any(ch.isalpha() for ch in tld):
            raise EmailValidationError("invalid top-level domain")
        return part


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

    return _Parser(normalized).parse().normalized


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
