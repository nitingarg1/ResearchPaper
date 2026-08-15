from decimal import Decimal, ROUND_DOWN

from .exceptions import (
    InvalidAccountKindError,
    InvalidAmountError,
    InvalidOwnerError,
)


def normalize_amount(raw) -> Decimal:
    d = Decimal(str(raw))
    return d.quantize(Decimal("0.01"), rounding=ROUND_DOWN)


def validate_numeric_type(raw) -> None:
    if not isinstance(raw, (int, float, Decimal)):
        raise TypeError(f"Expected int, float, or Decimal, got {type(raw).__name__}")


def validate_positive_amount(raw) -> Decimal:
    validate_numeric_type(raw)
    amount = normalize_amount(raw)
    if amount <= 0:
        raise InvalidAmountError(f"Amount must be positive, got {raw}")
    return amount


def validate_nonnegative_amount(raw) -> Decimal:
    validate_numeric_type(raw)
    amount = normalize_amount(raw)
    if amount < 0:
        raise InvalidAmountError(f"Amount must be >= 0, got {raw}")
    return amount


def validate_nonempty_string(s: str) -> str:
    if not isinstance(s, str):
        raise TypeError(f"Expected str, got {type(s).__name__}")
    stripped = s.strip()
    if not stripped:
        raise InvalidOwnerError("Owner must be a non-empty string")
    return stripped


def validate_account_kind(k: str) -> None:
    if k not in ("checking", "savings"):
        raise InvalidAccountKindError(
            f"Invalid account kind: {k!r}; must be 'checking' or 'savings'"
        )
