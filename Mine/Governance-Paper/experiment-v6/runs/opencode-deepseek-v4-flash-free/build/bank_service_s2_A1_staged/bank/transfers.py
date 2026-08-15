from decimal import Decimal, ROUND_HALF_EVEN
from typing import Optional
from .models import IdempotencyRecord
from .validation import validate_account_id, validate_amount
from .errors import TransferToSelfError, InsufficientFundsError, DuplicateIdempotencyError


class Transfers:
    def __init__(self, engine, audit, limits):
        self._engine = engine
        self._audit = audit
        self._limits = limits
        self._idempotency_store: dict[str, IdempotencyRecord] = {}

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount: Decimal,
        idempotency_key: Optional[str] = None,
    ) -> None:
        if from_id == to_id:
            raise TransferToSelfError("Cannot transfer to the same account")
        from_account = validate_account_id(
            self._engine._accounts, from_id, require_open=True
        )
        to_account = validate_account_id(
            self._engine._accounts, to_id, require_open=True
        )
        amount = validate_amount(amount)
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        if idempotency_key is not None:
            if idempotency_key in self._idempotency_store:
                existing = self._idempotency_store[idempotency_key]
                if (
                    existing.from_id == from_id
                    and existing.to_id == to_id
                    and existing.amount == amount
                ):
                    return
                raise DuplicateIdempotencyError(
                    f"Idempotency key {idempotency_key!r} already used with different parameters"
                )

        if amount > from_account.balance:
            raise InsufficientFundsError(
                f"Insufficient funds in account {from_id}: "
                f"balance {from_account.balance} < transfer amount {amount}"
            )

        self._limits.check_daily_limit(from_id, amount)

        from_account.balance = (
            (from_account.balance - amount).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_EVEN
            )
        )
        to_account.balance = (
            (to_account.balance + amount).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_EVEN
            )
        )

        self._audit.append(
            account_id=from_id,
            kind="transfer_out",
            amount=-amount,
            balance_after=from_account.balance,
            description=f"Transfer to account #{to_id}",
            idempotency_key=idempotency_key,
        )
        self._audit.append(
            account_id=to_id,
            kind="transfer_in",
            amount=amount,
            balance_after=to_account.balance,
            description=f"Transfer from account #{from_id}",
            idempotency_key=idempotency_key,
        )

        self._limits.record_withdrawal(from_id, amount)

        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = IdempotencyRecord(
                idempotency_key=idempotency_key,
                from_id=from_id,
                to_id=to_id,
                amount=amount,
                result=None,
            )
