"""Email validator (variant 7) — explicit finite-state machine over input characters."""

from __future__ import annotations

from enum import Enum, auto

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


class _State(Enum):
    START = auto()
    LOCAL = auto()
    LOCAL_DOT = auto()
    QUOTED = auto()
    AT = auto()
    DOMAIN_LABEL = auto()
    DOMAIN_DOT = auto()
    DONE = auto()


def _validate_local_atom(local: str) -> None:
    if not local or len(local) > _MAX_LOCAL_LEN:
        raise EmailValidationError("invalid local part")
    if local.startswith(".") or local.endswith(".") or ".." in local:
        raise EmailValidationError("invalid local part")
    for ch in local:
        if not (ch.isalnum() or ch in _LOCAL_ATOMS):
            raise EmailValidationError("invalid local part")


def _validate_domain(domain: str) -> str:
    if not domain or len(domain) > _MAX_DOMAIN_LEN:
        raise EmailValidationError("invalid domain")
    if domain.startswith(".") or domain.endswith(".") or ".." in domain:
        raise EmailValidationError("invalid domain")

    labels = domain.split(".")
    if len(labels) < 2:
        raise EmailValidationError("invalid domain")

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
        raise EmailValidationError("invalid top-level domain")
    return domain.lower()


def _run_fsm(email: str) -> tuple[str, str]:
    state = _State.START
    local_parts: list[str] = []
    domain_parts: list[str] = []
    current = ""
    quoted = False

    for ch in email:
        if state is _State.START:
            if ch == '"':
                state = _State.QUOTED
                current = '"'
                quoted = True
            elif ch == ".":
                raise EmailValidationError("invalid local part")
            elif ch == "@":
                raise EmailValidationError("invalid local part")
            elif ch.isalnum() or ch in _LOCAL_ATOMS:
                state = _State.LOCAL
                current = ch
            else:
                raise EmailValidationError(f"invalid character: {ch!r}")
            continue

        if state is _State.LOCAL:
            if ch == "@":
                local_parts.append(current)
                current = ""
                state = _State.AT
            elif ch == ".":
                local_parts.append(current)
                current = ""
                state = _State.LOCAL_DOT
            elif ch.isalnum() or ch in _LOCAL_ATOMS:
                current += ch
            else:
                raise EmailValidationError(f"invalid character: {ch!r}")
            continue

        if state is _State.LOCAL_DOT:
            if ch == "@":
                raise EmailValidationError("invalid local part")
            if ch == ".":
                raise EmailValidationError("invalid local part")
            if not (ch.isalnum() or ch in _LOCAL_ATOMS):
                raise EmailValidationError("invalid local part")
            current = ch
            state = _State.LOCAL
            continue

        if state is _State.QUOTED:
            current += ch
            if ch == '"':
                state = _State.LOCAL
                quoted = True
            elif ch in "\r\n":
                raise EmailValidationError("invalid quoted local part")
            continue

        if state is _State.AT:
            if ch == ".":
                raise EmailValidationError("invalid domain")
            if ch not in _DOMAIN_CHARS:
                raise EmailValidationError("invalid domain")
            current = ch
            state = _State.DOMAIN_LABEL
            continue

        if state is _State.DOMAIN_LABEL:
            if ch == ".":
                domain_parts.append(current)
                current = ""
                state = _State.DOMAIN_DOT
            elif ch in _DOMAIN_CHARS:
                current += ch
            else:
                raise EmailValidationError(f"invalid character: {ch!r}")
            continue

        if state is _State.DOMAIN_DOT:
            if ch == ".":
                raise EmailValidationError("invalid domain")
            if ch not in _DOMAIN_CHARS:
                raise EmailValidationError("invalid domain")
            current = ch
            state = _State.DOMAIN_LABEL
            continue

        raise EmailValidationError("unexpected trailing content")

    if state is _State.LOCAL:
        local_parts.append(current)
    elif state is _State.DOMAIN_LABEL:
        domain_parts.append(current)
    elif state in (_State.START, _State.LOCAL_DOT, _State.AT, _State.DOMAIN_DOT):
        raise EmailValidationError("incomplete email address")

    if "@" not in email:
        raise EmailValidationError("email must contain '@'")

    local = "".join(local_parts)
    if quoted and local.startswith('"') and local.endswith('"'):
        if local.count('"') != 2:
            raise EmailValidationError("invalid quoted local part")
    else:
        _validate_local_atom(local)

    domain = ".".join(domain_parts)
    normalized_domain = _validate_domain(domain)
    return local, normalized_domain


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

    local, domain = _run_fsm(normalized)
    return f"{local}@{domain}"


def is_valid_email(email: str) -> bool:
    """Return True if the email address is syntactically valid."""
    try:
        validate_email(email)
        return True
    except EmailValidationError:
        return False
