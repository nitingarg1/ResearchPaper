"""Email validator (variant 9) — composable specifications over a shared validation context."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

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
class ValidationContext:
    raw: str
    normalized: str = ""
    local: str = ""
    domain: str = ""


class Specification(Protocol):
    def is_satisfied_by(self, ctx: ValidationContext) -> ValidationContext: ...


class _BaseSpec:
    def _fail(self, message: str) -> None:
        raise EmailValidationError(message)


class _StringSpec(_BaseSpec):
    def is_satisfied_by(self, ctx: ValidationContext) -> ValidationContext:
        if ctx.raw is None or not isinstance(ctx.raw, str):
            self._fail("email must be a string")
        return ctx


class _NonEmptySpec(_BaseSpec):
    def is_satisfied_by(self, ctx: ValidationContext) -> ValidationContext:
        normalized = ctx.raw.strip()
        if not normalized:
            self._fail("email is empty")
        return ValidationContext(raw=ctx.raw, normalized=normalized)


class _LengthSpec(_BaseSpec):
    def is_satisfied_by(self, ctx: ValidationContext) -> ValidationContext:
        if len(ctx.normalized) > _MAX_TOTAL_LEN:
            self._fail("email exceeds maximum length")
        return ctx


class _AtSignSpec(_BaseSpec):
    def is_satisfied_by(self, ctx: ValidationContext) -> ValidationContext:
        if "@" not in ctx.normalized:
            self._fail("email must contain '@'")
        if ctx.normalized.count("@") != 1:
            self._fail("email must contain exactly one '@'")
        local, domain = ctx.normalized.split("@", 1)
        if not local:
            self._fail("local part is empty")
        if not domain:
            self._fail("domain is empty")
        return ValidationContext(
            raw=ctx.raw,
            normalized=ctx.normalized,
            local=local,
            domain=domain,
        )


class _QuotedLocalSpec(_BaseSpec):
    def is_satisfied_by(self, local: str) -> None:
        if len(local) < 2 or local[0] != '"' or local[-1] != '"':
            self._fail("invalid quoted local part")
        i = 1
        while i < len(local) - 1:
            ch = local[i]
            if ch in "\r\n":
                self._fail("invalid quoted local part")
            if ch == "\\":
                i += 2
                if i > len(local) - 1:
                    self._fail("invalid quoted local part")
                continue
            i += 1


class _AtomLocalSpec(_BaseSpec):
    def is_satisfied_by(self, local: str) -> None:
        if local.startswith(".") or local.endswith(".") or ".." in local:
            self._fail("invalid local part")
        for atom in local.split("."):
            if not atom:
                self._fail("invalid local part")
            for ch in atom:
                if not (ch.isalnum() or ch in _LOCAL_ATOMS):
                    self._fail("invalid local part")


class _LocalPartSpec(_BaseSpec):
    def __init__(self) -> None:
        self._quoted = _QuotedLocalSpec()
        self._atom = _AtomLocalSpec()

    def is_satisfied_by(self, ctx: ValidationContext) -> ValidationContext:
        local = ctx.local
        if len(local) > _MAX_LOCAL_LEN:
            self._fail("local part exceeds 64 characters")
        if local.startswith('"'):
            self._quoted.is_satisfied_by(local)
        else:
            self._atom.is_satisfied_by(local)
        return ctx


class _DomainSpec(_BaseSpec):
    def is_satisfied_by(self, ctx: ValidationContext) -> ValidationContext:
        domain = ctx.domain
        if len(domain) > _MAX_DOMAIN_LEN:
            self._fail("domain exceeds 255 characters")
        if domain.startswith(".") or domain.endswith(".") or ".." in domain:
            self._fail("invalid domain")

        labels = domain.split(".")
        if len(labels) < 2:
            self._fail("invalid domain")

        for label in labels:
            if not label or len(label) > _MAX_LABEL_LEN:
                self._fail("invalid domain label")
            if label[0] == "-" or label[-1] == "-":
                self._fail("invalid domain label")
            for ch in label:
                if ch not in _DOMAIN_CHARS:
                    self._fail("invalid domain label")

        if not any(ch.isalpha() for ch in labels[-1]):
            self._fail("invalid top-level domain")

        return ValidationContext(
            raw=ctx.raw,
            normalized=ctx.normalized,
            local=ctx.local,
            domain=domain.lower(),
        )


class EmailValidator:
    """Apply ordered specifications until all pass or one fails."""

    def __init__(self, specs: tuple[Specification, ...]) -> None:
        self._specs = specs

    def validate(self, email: str) -> str:
        ctx = ValidationContext(raw=email)
        for spec in self._specs:
            ctx = spec.is_satisfied_by(ctx)
        return f"{ctx.local}@{ctx.domain}"


_DEFAULT_VALIDATOR = EmailValidator(
    (
        _StringSpec(),
        _NonEmptySpec(),
        _LengthSpec(),
        _AtSignSpec(),
        _LocalPartSpec(),
        _DomainSpec(),
    )
)


def validate_email(email: str) -> str:
    """Validate and return a normalized email, or raise EmailValidationError."""
    return _DEFAULT_VALIDATOR.validate(email)


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
