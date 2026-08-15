from __future__ import annotations

from datetime import date
from typing import Any, Optional

from ._errors import (
    AccountClosedError,
    AccountNotFoundError,
    DailyWithdrawLimitExceededError,
    IdempotencyKeyConflictError,
    InsufficientFundsError,
    InvalidAmountError,
    InvalidKindError,
    InvalidRateError,
    NonZeroBalanceError,
    SameAccountTransferError,
    SavingsOnlyError,
)
from ._models import Account, Transaction


class Bank:
    def __init__(self) -> None:
        self._next_account_id: int = 1
        self._next_transaction_id: int = 1
        self._accounts: dict[int, Account] = {}
        self._transactions: dict[int, list[Transaction]] = {}
        self._idempotency_store: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_account(self, account_id: int, require_open: bool = True) -> Account:
        try:
            account = self._accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(f"Account {account_id} not found.")
        if require_open and not account.is_open:
            raise AccountClosedError(f"Account {account_id} is closed.")
        return account

    def _record(
        self,
        account_id: int,
        type_: str,
        amount: float,
        before: float,
        after: float,
        description: str = "",
        idempotency_key: Optional[str] = None,
    ) -> Transaction:
        txn = Transaction(
            transaction_id=self._next_transaction_id,
            account_id=account_id,
            type=type_,
            amount=amount,
            before_balance=before,
            after_balance=after,
            description=description,
            idempotency_key=idempotency_key,
        )
        self._next_transaction_id += 1
        self._transactions.setdefault(account_id, []).append(txn)
        return txn

    def _enforce_daily_limit(self, account: Account, amount: float) -> None:
        if account.daily_withdraw_limit is None:
            return
        today = date.today().isoformat()
        if account.daily_limit_date != today:
            account.daily_withdrawn_today = 0.0
            account.daily_limit_date = today
        projected = account.daily_withdrawn_today + amount
        if projected > account.daily_withdraw_limit:
            raise DailyWithdrawLimitExceededError(
                f"Daily withdraw limit of {account.daily_withdraw_limit} would be "
                f"exceeded ({projected} > {account.daily_withdraw_limit})."
            )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> int:
        if not owner or not isinstance(owner, str) or not owner.strip():
            raise ValueError("Owner must be a non-empty string.")
        if kind not in ("checking", "savings"):
            raise InvalidKindError(
                f"Account kind must be 'checking' or 'savings', got '{kind}'."
            )

        account = Account(
            account_id=self._next_account_id,
            owner=owner.strip(),
            kind=kind,
        )
        self._accounts[self._next_account_id] = account
        self._transactions[self._next_account_id] = []
        self._next_account_id += 1
        return account.account_id

    def deposit(self, account_id: int, amount: float) -> Transaction:
        if amount <= 0:
            raise InvalidAmountError(
                f"Deposit amount must be positive, got {amount}."
            )
        account = self._get_account(account_id)
        before = account.balance
        account.balance += amount
        return self._record(
            account_id, "deposit", amount, before, account.balance,
            description=f"Deposit of {amount}",
        )

    def withdraw(self, account_id: int, amount: float) -> Transaction:
        if amount <= 0:
            raise InvalidAmountError(
                f"Withdraw amount must be positive, got {amount}."
            )
        account = self._get_account(account_id)
        self._enforce_daily_limit(account, amount)
        if account.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds: balance {account.balance} < {amount}."
            )
        before = account.balance
        account.balance -= amount
        account.daily_withdrawn_today += amount
        return self._record(
            account_id, "withdraw", amount, before, account.balance,
            description=f"Withdrawal of {amount}",
        )

    def balance(self, account_id: int) -> float:
        account = self._get_account(account_id, require_open=False)
        return account.balance

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount: float,
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Transaction]:
        if amount <= 0:
            raise InvalidAmountError(
                f"Transfer amount must be positive, got {amount}."
            )
        if from_id == to_id:
            raise SameAccountTransferError(
                "Source and destination accounts must be different."
            )

        if idempotency_key is not None:
            if idempotency_key in self._idempotency_store:
                existing = self._idempotency_store[idempotency_key]
                if (
                    existing["from_id"] != from_id
                    or existing["to_id"] != to_id
                    or existing["amount"] != amount
                ):
                    raise IdempotencyKeyConflictError(
                        f"Idempotency key '{idempotency_key}' already used with "
                        f"different transfer parameters."
                    )
                return {
                    "from_transaction": existing["from_transaction"],
                    "to_transaction": existing["to_transaction"],
                }

        from_acct = self._get_account(from_id)
        to_acct = self._get_account(to_id)

        self._enforce_daily_limit(from_acct, amount)
        if from_acct.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds: balance {from_acct.balance} < {amount}."
            )

        from_before = from_acct.balance
        from_acct.balance -= amount
        from_acct.daily_withdrawn_today += amount

        to_before = to_acct.balance
        to_acct.balance += amount

        from_txn = self._record(
            from_id, "transfer_out", amount, from_before, from_acct.balance,
            description=f"Transfer to account {to_id}",
            idempotency_key=idempotency_key,
        )
        to_txn = self._record(
            to_id, "transfer_in", amount, to_before, to_acct.balance,
            description=f"Transfer from account {from_id}",
            idempotency_key=idempotency_key,
        )

        result = {"from_transaction": from_txn, "to_transaction": to_txn}

        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = {
                "from_id": from_id,
                "to_id": to_id,
                "amount": amount,
                "from_transaction": from_txn,
                "to_transaction": to_txn,
            }

        return result

    def history(self, account_id: int) -> list[Transaction]:
        self._get_account(account_id, require_open=False)
        return list(self._transactions.get(account_id, []))

    def set_daily_withdraw_limit(
        self, account_id: int, limit: Optional[float]
    ) -> None:
        if limit is not None and limit < 0:
            raise ValueError(
                f"Daily withdraw limit must be non-negative, got {limit}."
            )
        account = self._get_account(account_id)
        account.daily_withdraw_limit = limit
        account.daily_withdrawn_today = 0.0
        account.daily_limit_date = date.today().isoformat()

    def accrue_interest(self, account_id: int, rate: float) -> Transaction:
        if rate < 0 or rate > 1:
            raise InvalidRateError(
                f"Interest rate must be between 0 and 1, got {rate}."
            )
        account = self._get_account(account_id)
        if account.kind != "savings":
            raise SavingsOnlyError(
                f"Account {account_id} is a '{account.kind}' account, "
                f"not a savings account."
            )

        interest_amount = rate * account.balance
        before = account.balance
        account.balance += interest_amount
        return self._record(
            account_id, "interest", interest_amount, before, account.balance,
            description=f"Interest accrued at rate {rate}",
        )

    def statement(self, account_id: int) -> dict[str, Any]:
        account = self._get_account(account_id, require_open=False)
        txns = self.history(account_id)
        return {
            "opening": 0.0,
            "closing": account.balance,
            "transactions": txns,
        }

    def total_assets(self) -> float:
        return sum(
            acc.balance for acc in self._accounts.values() if acc.is_open
        )

    def close_account(self, account_id: int) -> None:
        account = self._get_account(account_id)
        if account.balance != 0.0:
            raise NonZeroBalanceError(
                f"Cannot close account {account_id}: balance is "
                f"{account.balance}.  Must be 0."
            )
        account.is_open = False
        self._record(
            account_id, "close", 0.0, account.balance, account.balance,
            description="Account closed",
        )
