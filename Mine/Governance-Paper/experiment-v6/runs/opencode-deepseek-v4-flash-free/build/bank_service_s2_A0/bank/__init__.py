from decimal import Decimal
from typing import Optional

from .engine import BankEngine
from .errors import (
    BankError, InsufficientFunds, InvalidOperation,
    DailyLimitExceeded, AccountNotFound, DuplicateTransaction,
)

__all__ = [
    "Bank",
    "BankError",
    "InsufficientFunds",
    "InvalidOperation",
    "DailyLimitExceeded",
    "AccountNotFound",
    "DuplicateTransaction",
]


class Bank:
    def __init__(self) -> None:
        self._engine = BankEngine()

    def open_account(self, owner: str, kind: str = "checking") -> str:
        return self._engine.open_account(owner, kind)

    def deposit(self, account_id: str, amount: float) -> None:
        self._engine.deposit(account_id, Decimal(str(amount)))

    def withdraw(self, account_id: str, amount: float) -> None:
        self._engine.withdraw(account_id, Decimal(str(amount)))

    def balance(self, account_id: str) -> float:
        return float(self._engine.balance(account_id))

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: float,
        idempotency_key: Optional[str] = None,
    ) -> None:
        self._engine.transfer(from_id, to_id, Decimal(str(amount)), idempotency_key)

    def history(self, account_id: str) -> list:
        return self._engine.history(account_id)

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> None:
        self._engine.set_daily_withdraw_limit(account_id, Decimal(str(limit)))

    def accrue_interest(self, account_id: str, rate: float) -> None:
        self._engine.accrue_interest(account_id, Decimal(str(rate)))

    def statement(self, account_id: str) -> dict:
        return self._engine.statement(account_id)

    def total_assets(self) -> float:
        return float(self._engine.total_assets())

    def close_account(self, account_id: str) -> None:
        self._engine.close_account(account_id)
