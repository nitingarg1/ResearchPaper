from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from .account import Account, Transaction, new_account_id
from .errors import (
    AccountNotFound,
    DailyLimitExceeded,
    DuplicateTransaction,
    InsufficientFunds,
    InvalidOperation,
)


class BankEngine:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._idempotency: dict[str, dict] = {}

    def _require_open_account(self, account_id: str) -> Account:
        acc = self._accounts.get(account_id)
        if acc is None:
            raise AccountNotFound(account_id)
        if not acc.is_open:
            raise InvalidOperation(f"Account {account_id!r} is closed")
        return acc

    def _today_withdrawals(self, account_id: str) -> Decimal:
        today_d = date.today()
        total = Decimal("0")
        acc = self._accounts[account_id]
        for txn in acc.transactions:
            if txn.timestamp.date() == today_d and txn.type in ("withdrawal", "transfer_out"):
                total += txn.amount
        return total

    def _check_withdraw_limit(self, account: Account, amount: Decimal) -> None:
        if account.daily_withdraw_limit is not None:
            today_total = self._today_withdrawals(account.account_id)
            if today_total + amount > account.daily_withdraw_limit:
                raise DailyLimitExceeded(
                    account.account_id,
                    account.daily_withdraw_limit,
                    today_total + amount,
                )

    def open_account(self, owner: str, kind: str = "checking") -> str:
        if kind not in ("checking", "savings"):
            raise InvalidOperation(
                f"Account kind must be 'checking' or 'savings', got {kind!r}"
            )
        account_id = new_account_id()
        self._accounts[account_id] = Account(
            account_id=account_id, owner=owner, kind=kind
        )
        return account_id

    def deposit(self, account_id: str, amount: Decimal) -> None:
        if amount <= 0:
            raise InvalidOperation("Deposit amount must be positive")
        acc = self._require_open_account(account_id)
        acc.balance += amount
        acc.transactions.append(
            Transaction(
                timestamp=datetime.utcnow(),
                type="deposit",
                amount=amount,
                balance_after=acc.balance,
            )
        )

    def withdraw(self, account_id: str, amount: Decimal) -> None:
        if amount <= 0:
            raise InvalidOperation("Withdrawal amount must be positive")
        acc = self._require_open_account(account_id)
        self._check_withdraw_limit(acc, amount)
        if acc.balance < amount:
            raise InsufficientFunds(account_id, acc.balance, amount)
        acc.balance -= amount
        acc.transactions.append(
            Transaction(
                timestamp=datetime.utcnow(),
                type="withdrawal",
                amount=amount,
                balance_after=acc.balance,
            )
        )

    def balance(self, account_id: str) -> Decimal:
        return self._require_open_account(account_id).balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: Decimal,
        idempotency_key: Optional[str] = None,
    ) -> None:
        if idempotency_key is not None:
            if idempotency_key in self._idempotency:
                raise DuplicateTransaction(
                    f"Idempotency key {idempotency_key!r} has already been used"
                )

        if amount <= 0:
            raise InvalidOperation("Transfer amount must be positive")

        from_acc = self._require_open_account(from_id)
        to_acc = self._require_open_account(to_id)

        self._check_withdraw_limit(from_acc, amount)

        if from_acc.balance < amount:
            raise InsufficientFunds(from_id, from_acc.balance, amount)

        from_acc.balance -= amount
        to_acc.balance += amount

        now = datetime.utcnow()

        from_acc.transactions.append(
            Transaction(
                timestamp=now,
                type="transfer_out",
                amount=amount,
                from_account=from_id,
                to_account=to_id,
                balance_after=from_acc.balance,
                idempotency_key=idempotency_key,
            )
        )
        to_acc.transactions.append(
            Transaction(
                timestamp=now,
                type="transfer_in",
                amount=amount,
                from_account=from_id,
                to_account=to_id,
                balance_after=to_acc.balance,
                idempotency_key=idempotency_key,
            )
        )

        if idempotency_key is not None:
            self._idempotency[idempotency_key] = {
                "from_id": from_id,
                "to_id": to_id,
                "amount": str(amount),
            }

    def history(self, account_id: str) -> list:
        acc = self._require_open_account(account_id)
        return [t.to_dict() for t in acc.transactions]

    def set_daily_withdraw_limit(self, account_id: str, limit: Decimal) -> None:
        acc = self._require_open_account(account_id)
        if limit < 0:
            raise InvalidOperation("Daily withdrawal limit cannot be negative")
        acc.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate: Decimal) -> None:
        acc = self._require_open_account(account_id)
        if acc.kind != "savings":
            raise InvalidOperation("Interest can only be accrued on savings accounts")
        if rate < 0:
            raise InvalidOperation("Interest rate cannot be negative")
        interest = (acc.balance * rate).quantize(Decimal("0.01"))
        if interest > 0:
            acc.balance += interest
            acc.transactions.append(
                Transaction(
                    timestamp=datetime.utcnow(),
                    type="interest",
                    amount=interest,
                    balance_after=acc.balance,
                )
            )

    def statement(self, account_id: str) -> dict:
        acc = self._require_open_account(account_id)
        return {
            "opening": "0",
            "closing": str(acc.balance),
            "transactions": [t.to_dict() for t in acc.transactions],
        }

    def total_assets(self) -> Decimal:
        return sum((a.balance for a in self._accounts.values() if a.is_open), Decimal("0"))

    def close_account(self, account_id: str) -> None:
        acc = self._require_open_account(account_id)
        if acc.balance != 0:
            raise InvalidOperation(
                f"Cannot close account {account_id!r} with non-zero balance ({acc.balance})"
            )
        acc.is_open = False
