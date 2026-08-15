"""Email validator (variant 4) — single-pass state machine, no regex."""

from __future__ import annotations

from enum import Enum, auto


class _State(Enum):
    LOCAL = auto()
    LOCAL_DOT = auto()
    QUOTED = auto()
    QUOTED_ESCAPE = auto()
    AT = auto()
    DOMAIN = auto()
    DOMAIN_DOT = auto()


_LOCAL_SPECIAL = set("!#$%&'*+-/=?^_`{|}~")
_DOMAIN_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-")


def is_valid_email(email: str) -> bool:
    """Return True if email is syntactically valid."""
    if email is None or not isinstance(email, str):
        return False

    value = email.strip()
    if not value:
        return False
    if "@" not in value:
        return False
    if len(value) > 254:
        return False

    state = _State.LOCAL
    local_len = 0
    domain_len = 0
    label_len = 0
    labels = 0
    saw_tld_alpha = False
  quoted = False

    for i, ch in enumerate(value):
        if state in (_State.LOCAL, _State.LOCAL_DOT):
            if ch == "@":
                if local_len == 0 or (not quoted and value[0] == "."):
                    return False
                state = _State.AT
                continue
            if ch == '"':
                if local_len != 0 or quoted:
                    return False
                quoted = True
                state = _State.QUOTED
                continue
            if ch == ".":
                if local_len == 0 or state is _State.LOCAL_DOT:
                    return False
                state = _State.LOCAL_DOT
                continue
            if ch.isalnum() or ch in _LOCAL_SPECIAL:
                if local_len >= 64:
                    return False
                local_len += 1
                state = _State.LOCAL
                continue
            return False

        if state is _State.QUOTED:
            if ch == "\\":
                state = _State.QUOTED_ESCAPE
                continue
            if ch == '"':
                state = _State.LOCAL
                continue
            if ch in "\r\n":
                return False
            if local_len >= 64:
                return False
            local_len += 1
            continue

        if state is _State.QUOTED_ESCAPE:
            if local_len >= 64:
                return False
            local_len += 1
            state = _State.QUOTED
            continue

        if state is _State.AT:
            if ch == ".":
                return False
            if ch not in _DOMAIN_CHARS:
                return False
            domain_len += 1
            label_len = 1
            labels = 1
            saw_tld_alpha = ch.isalpha()
            state = _State.DOMAIN
            continue

        if state is _State.DOMAIN:
            if ch == ".":
                if label_len == 0 or value[i - 1] == "-":
                    return False
                labels += 1
                label_len = 0
                saw_tld_alpha = False
                state = _State.DOMAIN_DOT
                continue
            if ch not in _DOMAIN_CHARS:
                return False
            if domain_len >= 255 or label_len >= 63:
                return False
            domain_len += 1
            label_len += 1
            if labels >= 1 and ch.isalpha():
                saw_tld_alpha = True
            state = _State.DOMAIN
            continue

        if state is _State.DOMAIN_DOT:
            if ch == ".":
                return False
            if ch not in _DOMAIN_CHARS:
                return False
            if domain_len >= 255 or label_len >= 63:
                return False
            domain_len += 1
            label_len = 1
            if ch.isalpha():
                saw_tld_alpha = True
            state = _State.DOMAIN
            continue

    if state in (_State.LOCAL_DOT, _State.QUOTED, _State.QUOTED_ESCAPE, _State.AT):
        return False
    if state not in (_State.DOMAIN, _State.LOCAL):
        return False
    if state is _State.LOCAL:
        return False
    if labels < 2 or label_len == 0 or value[-1] == "-":
        return False
    return saw_tld_alpha and label_len >= 2


def validate_email(email: str) -> str:
    """Return normalized email or raise ValueError."""
    if not is_valid_email(email):
        raise ValueError(f"Invalid email address: {email!r}")
    normalized = email.strip()
    local, domain = normalized.rsplit("@", 1)
    return f"{local}@{domain.lower()}"
