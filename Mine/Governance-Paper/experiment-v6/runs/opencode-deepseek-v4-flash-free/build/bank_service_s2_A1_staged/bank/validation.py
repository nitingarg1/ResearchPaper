from decimal import Decimal, ROUND_HALF_EVEN
from .errors import (
    InvalidAmountError,
    InvalidOwnerError,
    InvalidAccountKindError,
    AccountNotFoundError,
    AccountClosedError,
)


def validate_owner(owner: str) -> str:
    stripped = owner.strip()
    if not stripped:
        raise InvalidOwnerError("Owner name must be non-empty")
    return stripped


def validate_amount(value) -> Decimal:
    if isinstance(value, float):
        value = Decimal(repr(value))
    elif not isinstance(value, Decimal):
        try:
            value = Decimal(str(value))
        except Exception:
            raise InvalidAmountError(f"Cannot convert {value!r} to Decimal")
    if value <= 0:
        raise InvalidAmountError(f"Amount must be positive, got {value}")
    quantized = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    if quantized != value:
        raise InvalidAmountError(
            f"Amount must have at most 2 decimal places, got {value}"
        )
    return value


def validate_account_exists(accounts: dict, account_id: int):
    if account_id not in accounts:
        from .errors import AccountNotFoundError
        raise AccountNotFoundError(f"Account {account_id} not found")


def validate_account_open(account):
    if not account.is_open:
        from .errors import AccountClosedError
        raise AccountClosedError(f"Account {account.account_id} is closed")


def validate_account_id(accounts: dict, account_id: int, require_open: bool = True):
    validate_account_exists(accounts, account_id)
    acc = accounts[account_id]
    if require_open:
        validate_account_open(acc)
    return acc


def validate_kind(kind: str):
    if kind not in ("checking", "savings"):
        raise InvalidAccountKindError(
            f"Account kind must be 'checking' or 'savings', got {kind!r}"
        )


def validate_rate(rate) -> Decimal:
    if isinstance(rate, float):
        rate = Decimal(repr(rate))
    elif not isinstance(rate, Decimal):
        try:
            rate = Decimal(str(rate))
        except Exception:
            raise InvalidAmountError(f"Cannot convert rate {rate!r} to Decimal")
    if rate < 0:
        raise InvalidAmountError(f"Rate must be non-negative, got {rate}")
    return rate
