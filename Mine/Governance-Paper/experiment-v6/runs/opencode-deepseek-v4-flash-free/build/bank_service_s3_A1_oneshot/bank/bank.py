from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional
from uuid import uuid4

from .exceptions import (
    AccountClosedError,
    AccountNotFoundError,
    BalanceNotZeroError,
    DailyLimitExceededError,
    IdempotencyConflictError,
    InsufficientFundsError,
    OperationNotAllowedError,
)


@dataclass
class Account:
    id: str
    owner: str
    kind: str
    balance: Decimal = Decimal("0")
    daily_withdraw_limit: Optional[Decimal] = None
    is_open: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    closed_at: Optional[datetime] = None


Transaction = Dict[str, Any]


def _to_decimal(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


class Bank:
    def __init__(self) -> None:
        self._accounts: Dict[str, Account] = {}
        self._transactions: Dict[str, List[Transaction]] = {}
        self._idempotency: Dict[str, Dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> str:
        if not owner or not owner.strip():
            raise ValueError("owner must be a non-empty string")
        if kind not in ("checking", "savings"):
            raise ValueError("kind must be 'checking' or 'savings'")

        account_id = uuid4().hex
        self._accounts[account_id] = Account(
            id=account_id,
            owner=owner.strip(),
            kind=kind,
        )
        self._transactions[account_id] = []
        return account_id

    def deposit(self, account_id: str, amount) -> None:
        amount = _to_decimal(amount)
        if amount <= 0:
            raise ValueError("deposit amount must be positive")

        account = self._require_open(account_id)
        before = account.balance
        account.balance += amount
        self._record_transaction(
            account_id, "deposit", amount, before,
            f"Deposit of {amount}",
        )

    def withdraw(self, account_id: str, amount) -> None:
        amount = _to_decimal(amount)
        if amount <= 0:
            raise ValueError("withdrawal amount must be positive")

        account = self._require_open(account_id)
        self._enforce_daily_limit(account_id, amount)
        if account.balance < amount:
            raise InsufficientFundsError(account_id, account.balance, amount)

        before = account.balance
        account.balance -= amount
        self._record_transaction(
            account_id, "withdrawal", amount, before,
            f"Withdrawal of {amount}",
        )

    def balance(self, account_id: str) -> Decimal:
        return self._require(account_id).balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount,
        idempotency_key: Optional[str] = None,
    ) -> None:
        amount = _to_decimal(amount)
        if amount <= 0:
            raise ValueError("transfer amount must be positive")
        if from_id == to_id:
            raise ValueError("cannot transfer to the same account")

        # Idempotency check
        if idempotency_key is not None:
            existing = self._idempotency.get(idempotency_key)
            if existing is not None:
                match = (
                    existing["from_id"] == from_id
                    and existing["to_id"] == to_id
                    and existing["amount"] == amount
                )
                if match:
                    return
                raise IdempotencyConflictError(
                    idempotency_key,
                    (existing["from_id"], existing["to_id"], existing["amount"]),
                    (from_id, to_id, amount),
                )

        src = self._require_open(from_id)
        dst = self._require_open(to_id)

        self._enforce_daily_limit(from_id, amount)
        if src.balance < amount:
            raise InsufficientFundsError(from_id, src.balance, amount)

        src_before = src.balance
        dst_before = dst.balance

        src.balance -= amount
        dst.balance += amount

        txn_out_id = self._record_transaction(
            from_id, "transfer_out", amount, src_before,
            f"Transfer of {amount} to {to_id}",
        )
        txn_in_id = self._record_transaction(
            to_id, "transfer_in", amount, dst_before,
            f"Transfer of {amount} from {from_id}",
        )

        if idempotency_key is not None:
            self._idempotency[idempotency_key] = {
                "from_id": from_id,
                "to_id": to_id,
                "amount": amount,
                "timestamp": datetime.now(timezone.utc),
                "txn_out_id": txn_out_id,
                "txn_in_id": txn_in_id,
            }

    def history(self, account_id: str) -> List[Transaction]:
        self._require(account_id)
        return list(self._transactions.get(account_id, []))

    def set_daily_withdraw_limit(self, account_id: str, limit) -> None:
        account = self._require(account_id)
        if limit is not None:
            limit = _to_decimal(limit)
            if limit < 0:
                raise ValueError("daily withdrawal limit must be non-negative")
        account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate) -> None:
        rate = _to_decimal(rate)
        if rate < 0:
            raise ValueError("interest rate must be non-negative")

        account = self._require_open(account_id)
        if account.kind != "savings":
            raise OperationNotAllowedError(
                f"Interest can only be accrued on savings accounts, "
                f"'{account_id}' is a {account.kind} account"
            )

        interest = (account.balance * rate).quantize(Decimal("0.01"))
        before = account.balance
        account.balance += interest
        self._record_transaction(
            account_id, "interest", interest, before,
            f"Interest accrued at rate {rate}",
        )

    def statement(self, account_id: str) -> Dict[str, Any]:
        account = self._require(account_id)
        txn_list = self.history(account_id)
        return {
            "opening": Decimal("0"),
            "closing": account.balance,
            "transactions": txn_list,
        }

    def total_assets(self) -> Decimal:
        return sum(
            a.balance for a in self._accounts.values() if a.is_open
        ).quantize(Decimal("0.01"))

    def close_account(self, account_id: str) -> None:
        account = self._require(account_id)
        if not account.is_open:
            raise AccountClosedError(account_id)
        if account.balance != 0:
            raise BalanceNotZeroError(account_id, account.balance)
        account.is_open = False
        account.closed_at = datetime.now(timezone.utc)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _require(self, account_id: str) -> Account:
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(account_id)
        return account

    def _require_open(self, account_id: str) -> Account:
        account = self._require(account_id)
        if not account.is_open:
            raise AccountClosedError(account_id)
        return account

    def _record_transaction(
        self,
        account_id: str,
        txn_type: str,
        amount: Decimal,
        balance_before: Decimal,
        description: str,
    ) -> str:
        txn_id = uuid4().hex
        record: Transaction = {
            "id": txn_id,
            "type": txn_type,
            "amount": amount,
            "balance_before": balance_before,
            "balance_after": self._accounts[account_id].balance,
            "timestamp": datetime.now(timezone.utc),
            "description": description,
        }
        self._transactions.setdefault(account_id, []).append(record)
        return txn_id

    def _today_withdrawal_sum(self, account_id: str) -> Decimal:
        today = datetime.now(timezone.utc).date()
        total = Decimal("0")
        for txn in self._transactions.get(account_id, []):
            if txn["type"] in ("withdrawal", "transfer_out"):
                if txn["timestamp"].date() == today:
                    total += txn["amount"]
        return total

    def _enforce_daily_limit(self, account_id: str, amount: Decimal) -> None:
        account = self._require(account_id)
        if account.daily_withdraw_limit is None:
            return
        already = self._today_withdrawal_sum(account_id)
        if already + amount > account.daily_withdraw_limit:
            raise DailyLimitExceededError(
                account_id, account.daily_withdraw_limit, already + amount,
            )
