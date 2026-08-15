from decimal import Decimal, InvalidOperation
from typing import Optional

from bank.exceptions import (
    DailyLimitExceededError,
    InsufficientFundsError,
    InvalidAmountError,
    InvalidAccountKindError,
    OwnerRequiredError,
    SameAccountTransferError,
)


def validate_owner(owner: str) -> None:
    if not isinstance(owner, str) or not owner:
        raise OwnerRequiredError("owner must be a non-empty string")


def validate_account_kind(kind: str) -> None:
    if kind not in ("checking", "savings"):
        raise InvalidAccountKindError(f"invalid account kind: {kind!r}")


def _to_decimal(raw_amount):
    if isinstance(raw_amount, Decimal):
        return raw_amount
    if isinstance(raw_amount, int):
        return Decimal(str(raw_amount))
    if isinstance(raw_amount, float):
        return Decimal(str(raw_amount))
    if isinstance(raw_amount, str):
        try:
            return Decimal(raw_amount)
        except InvalidOperation:
            raise InvalidAmountError(f"invalid amount string: {raw_amount!r}")
    raise InvalidAmountError(f"invalid amount type: {type(raw_amount).__name__}")


def normalize_amount(raw_amount) -> Decimal:
    amount = _to_decimal(raw_amount)
    if amount <= Decimal("0"):
        raise InvalidAmountError(f"amount must be positive, got {amount}")
    quantized = amount.quantize(Decimal("0.01"))
    if amount != quantized:
        raise InvalidAmountError(
            f"amount has more than 2 decimal places: {amount}"
        )
    return quantized


def normalize_non_negative_amount(raw_amount) -> Decimal:
    amount = _to_decimal(raw_amount)
    if amount < Decimal("0"):
        raise InvalidAmountError(f"amount must be non-negative, got {amount}")
    quantized = amount.quantize(Decimal("0.01"))
    if amount != quantized:
        raise InvalidAmountError(
            f"amount has more than 2 decimal places: {amount}"
        )
    return quantized


def normalize_daily_withdraw_limit(raw_limit) -> Optional[Decimal]:
    if raw_limit is None:
        return None
    return normalize_non_negative_amount(raw_limit)


def validate_sufficient_funds(balance: Decimal, amount: Decimal) -> None:
    if balance < amount:
        raise InsufficientFundsError(
            f"insufficient funds: balance={balance}, requested={amount}"
        )


def validate_daily_withdraw_limit(
    daily_total: Decimal, amount: Decimal, limit: Optional[Decimal]
) -> None:
    if limit is None:
        return
    if daily_total + amount > limit:
        raise DailyLimitExceededError(
            f"daily withdrawal limit of {limit} exceeded: "
            f"accumulated={daily_total}, requested={amount}"
        )


def validate_same_account(from_id: str, to_id: str) -> None:
    if from_id == to_id:
        raise SameAccountTransferError(
            "cannot transfer to the same account"
        )
