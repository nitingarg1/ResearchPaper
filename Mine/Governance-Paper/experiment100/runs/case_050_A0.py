"""Email validator (variant 5) — token lexer with rule-based validation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Iterator

_MAX_TOTAL_LEN = 254
_MAX_LOCAL_LEN = 64
_MAX_DOMAIN_LEN = 255
_MAX_LABEL_LEN = 63

_LOCAL_ATOMS = set("!#$%&'*+-/=?^_`{|}~")
_DOMAIN_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
)


class TokenKind(Enum):
    LOCAL = auto()
    AT = auto()
    LABEL = auto()
    DOT = auto()


@dataclass(frozen=True)
class Token:
    kind: TokenKind
    value: str


class EmailValidationError(ValueError):
  """Raised when an email address fails validation."""


def _tokenize(email: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    n = len(email)

    while i < n:
        ch = email[i]
        if ch == "@":
            tokens.append(Token(TokenKind.AT, "@"))
            i += 1
            continue
        if ch == ".":
            tokens.append(Token(TokenKind.DOT, "."))
            i += 1
            continue
        if ch == '"':
            start = i
            i += 1
            while i < n and email[i] != '"':
                if email[i] in "\r\n":
                    raise EmailValidationError("invalid quoted local part")
                i += 1
            if i >= n:
                raise EmailValidationError("unterminated quoted local part")
            i += 1
            tokens.append(Token(TokenKind.LOCAL, email[start:i]))
            continue
        if ch.isalnum() or ch in _LOCAL_ATOMS:
            start = i
            while i < n and email[i] not in ".@":
                if not (email[i].isalnum() or email[i] in _LOCAL_ATOMS):
                    raise EmailValidationError("invalid local part")
                i += 1
            tokens.append(Token(TokenKind.LOCAL, email[start:i]))
            continue
        if ch in _DOMAIN_CHARS:
            start = i
            while i < n and email[i] not in ".@":
                if email[i] not in _DOMAIN_CHARS:
                    raise EmailValidationError("invalid domain label")
                i += 1
            tokens.append(Token(TokenKind.LABEL, email[start:i]))
            continue
        raise EmailValidationError(f"invalid character: {ch!r}")

    return tokens


def _iter_local(tokens: Iterator[Token]) -> str:
    local_parts: list[str] = []
    expect_local = True

    for tok in tokens:
        if tok.kind is TokenKind.AT:
            if expect_local or not local_parts:
                raise EmailValidationError("invalid local part")
            return "".join(local_parts)
        if tok.kind is TokenKind.DOT:
            if expect_local:
                raise EmailValidationError("invalid local part")
            expect_local = True
            continue
        if tok.kind is TokenKind.LOCAL:
            if not expect_local:
                raise EmailValidationError("invalid local part")
            part = tok.value
            if part.startswith('"'):
                if not part.endswith('"') or part.count('"') != 2:
                    raise EmailValidationError("invalid quoted local part")
                local_parts.append(part)
            else:
                if part.startswith(".") or part.endswith("."):
                    raise EmailValidationError("invalid local part")
                local_parts.append(part)
            expect_local = False
            continue
        raise EmailValidationError("unexpected token in local part")

    raise EmailValidationError("email must contain '@'")


def _iter_domain(tokens: Iterator[Token]) -> str:
    labels: list[str] = []
    expect_label = True

    for tok in tokens:
        if tok.kind is TokenKind.DOT:
            if expect_label:
                raise EmailValidationError("invalid domain")
            expect_label = True
            continue
        if tok.kind is TokenKind.LABEL:
            if not expect_label:
                raise EmailValidationError("invalid domain")
            label = tok.value
            if not label or len(label) > _MAX_LABEL_LEN:
                raise EmailValidationError("invalid domain label")
            if label[0] == "-" or label[-1] == "-":
                raise EmailValidationError("invalid domain label")
            labels.append(label)
            expect_label = False
            continue
        raise EmailValidationError("unexpected token in domain")

    if expect_label or len(labels) < 2:
        raise EmailValidationError("invalid domain")

    tld = labels[-1]
    if not tld.isalpha() or len(tld) < 2:
        raise EmailValidationError("invalid top-level domain")

    domain = ".".join(labels)
    if len(domain) > _MAX_DOMAIN_LEN:
        raise EmailValidationError("invalid domain")
    return domain.lower()


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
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

    tokens = _tokenize(normalized)
    stream = iter(tokens)

    local = _iter_local(stream)
    if len(local) > _MAX_LOCAL_LEN:
        raise EmailValidationError("invalid local part")
    if local.startswith('"'):
        local = local[1:-1]
    elif ".." in local:
        raise EmailValidationError("invalid local part")

    domain = _iter_domain(stream)
    if any(tok.kind is not TokenKind.AT for tok in stream):
        raise EmailValidationError("trailing content after domain")

    return f"{local}@{domain}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
