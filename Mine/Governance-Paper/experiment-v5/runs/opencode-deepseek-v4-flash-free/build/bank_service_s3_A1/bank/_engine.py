from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional

from ._account import Account
from ._errors import (
    AccountClosedError,
    AccountNotFoundError,
    DailyLimitExceededError,
    InsufficientFundsError,
    ValidationError,
)
from ._transaction import IdempotencyRecord, TransactionRecord


def _to_decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        return Decimal(str(value))
    return Decimal(value)


class BankEngine:
    def __init__(self) -> None:
        self._accounts: dict[int, Account] = {}
        self._next_account_id: int = 1
        self._transactions: list[TransactionRecord] = []
        self._next_txn_id: int = 1
        self._idempotency_store: dict[str, IdempotencyRecord] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_account(self, account_id: int) -> Account:
        try:
            return self._accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(
                f"Account {account_id} does not exist"
            ) from None

    def _ensure_open(self, account_id: int) -> Account:
        acct = self._get_account(account_id)
        if acct.is_closed:
            raise AccountClosedError(
                f"Account {account_id} is closed"
            )
        return acct

    def _ensure_positive_amount(self, amount: Decimal) -> None:
        if amount <= 0:
            raise ValidationError("Amount must be positive")

    def _reset_daily_counter_if_new_day(self, acct: Account) -> None:
        today = date.today()
        if acct.withdraw_reset_date < today:
            acct.withdrawn_today = Decimal(0)
            acct.withdraw_reset_date = today

    def _check_daily_limit(self, acct: Account, amount: Decimal) -> None:
        self._reset_daily_counter_if_new_day(acct)
        if acct.daily_withdraw_limit is not None:
            projected = acct.withdrawn_today + amount
            if projected > acct.daily_withdraw_limit:
                raise DailyLimitExceededError(
                    f"Withdrawal of {amount} would exceed daily limit of "
                    f"{acct.daily_withdraw_limit} "
                    f"(already withdrawn {acct.withdrawn_today} today)"
                )

    def _record_transaction(
        self,
        account_id: int,
        txn_type: str,
        amount: Decimal,
        balance_snapshot: Decimal,
        description: str,
        related_account_id: Optional[int] = None,
        idempotency_key: Optional[str] = None,
    ) -> TransactionRecord:
        txn = TransactionRecord(
            id=self._next_txn_id,
            account_id=account_id,
            type=txn_type,
            amount=amount,
            balance_snapshot=balance_snapshot,
            timestamp=datetime.utcnow(),
            description=description,
            related_account_id=related_account_id,
            idempotency_key=idempotency_key,
        )
        self._transactions.append(txn)
        self._next_txn_id += 1
        return txn

    # ------------------------------------------------------------------
    # Public operations
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> int:
        if not isinstance(owner, str) or not owner.strip():
            raise ValidationError("Owner must be a non-empty string")
        if kind not in ("checking", "savings"):
            raise ValidationError(
                "Account kind must be 'checking' or 'savings'"
            )

        acct = Account(
            account_id=self._next_account_id,
            owner=owner.strip(),
            kind=kind,
        )
        self._accounts[acct.account_id] = acct
        self._next_account_id += 1
        return acct.account_id

    def deposit(self, account_id: int, amount: Any) -> Decimal:
        amount = _to_decimal(amount)
        acct = self._ensure_open(account_id)
        self._ensure_positive_amount(amount)

        acct.balance += amount
        self._record_transaction(
            account_id, "deposit", amount, acct.balance,
            f"Deposit of {amount}",
        )
        return acct.balance

    def withdraw(self, account_id: int, amount: Any) -> Decimal:
        amount = _to_decimal(amount)
        acct = self._ensure_open(account_id)
        self._ensure_positive_amount(amount)
        self._check_daily_limit(acct, amount)

        if acct.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds in account {account_id}: "
                f"balance={acct.balance}, required={amount}"
            )

        acct.balance -= amount
        acct.withdrawn_today += amount
        self._record_transaction(
            account_id, "withdrawal", amount, acct.balance,
            f"Withdrawal of {amount}",
        )
        return acct.balance

    def balance(self, account_id: int) -> Decimal:
        return self._get_account(account_id).balance

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount: Any,
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Decimal]:
        amount = _to_decimal(amount)

        # Idempotency: if key exists, return previous result without mutation.
        if idempotency_key is not None:
            existing = self._idempotency_store.get(idempotency_key)
            if existing is not None:
                return {
                    "from_new_balance": existing.from_new_balance,
                    "to_new_balance": existing.to_new_balance,
                }

        if from_id == to_id:
            raise ValidationError("Cannot transfer to the same account")
        self._ensure_positive_amount(amount)

        src = self._ensure_open(from_id)
        dst = self._ensure_open(to_id)
        self._check_daily_limit(src, amount)

        if src.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds in account {from_id}: "
                f"balance={src.balance}, required={amount}"
            )

        src.balance -= amount
        src.withdrawn_today += amount
        dst.balance += amount
        now = datetime.utcnow()

        self._record_transaction(
            from_id, "transfer_out", amount, src.balance,
            f"Transfer of {amount} to account {to_id}",
            related_account_id=to_id,
            idempotency_key=idempotency_key,
        )
        self._record_transaction(
            to_id, "transfer_in", amount, dst.balance,
            f"Transfer of {amount} from account {from_id}",
            related_account_id=from_id,
            idempotency_key=idempotency_key,
        )

        result = {
            "from_new_balance": src.balance,
            "to_new_balance": dst.balance,
        }

        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = IdempotencyRecord(
                idempotency_key=idempotency_key,
                from_id=from_id,
                to_id=to_id,
                amount=amount,
                from_new_balance=src.balance,
                to_new_balance=dst.balance,
                timestamp=now,
            )

        return result

    def history(self, account_id: int) -> list[TransactionRecord]:
        self._get_account(account_id)
        return [
            t for t in self._transactions
            if t.account_id == account_id
        ]

    def set_daily_withdraw_limit(
        self, account_id: int, limit: Any
    ) -> None:
        self._ensure_open(account_id)
        if limit is not None:
            limit = _to_decimal(limit)
            if limit < 0:
                raise ValidationError(
                    "Daily withdraw limit cannot be negative"
                )
        self._accounts[account_id].daily_withdraw_limit = limit

    def accrue_interest(self, account_id: int, rate: Any) -> Decimal:
        rate = _to_decimal(rate)
        acct = self._ensure_open(account_id)
        if acct.kind != "savings":
            raise ValidationError(
                "Interest can only be accrued on savings accounts"
            )
        if rate < 0:
            raise ValidationError("Interest rate cannot be negative")

        interest = (acct.balance * rate).quantize(Decimal("0.01"))
        if interest > 0:
            acct.balance += interest
            self._record_transaction(
                account_id, "interest", interest, acct.balance,
                f"Interest accrued at rate {rate}",
            )
        return acct.balance

    def statement(self, account_id: int) -> dict:
        acct = self._get_account(account_id)
        txns = self.history(account_id)
        return {
            "opening": Decimal(0),
            "closing": acct.balance,
            "transactions": txns,
        }

    def total_assets(self) -> Decimal:
        return sum(
            (acct.balance for acct in self._accounts.values()
             if not acct.is_closed),
            Decimal(0),
        )

    def close_account(self, account_id: int) -> None:
        acct = self._ensure_open(account_id)
        if acct.balance != 0:
            raise ValidationError(
                f"Cannot close account {account_id} with non-zero balance"
            )
        acct.closed_at = datetime.utcnow()
