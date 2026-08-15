from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List

from .constants import CHECKING, SAVINGS, VALID_ACCOUNT_KINDS
from .exceptions import (
    InvalidAmountError,
    InsufficientFundsError,
    DailyLimitExceededError,
    InvalidAccountTypeError,
)
from .transaction import TransactionRecord


@dataclass
class Account:
    account_id: str
    owner: str
    kind: str
    _balance: float = 0.0
    _daily_withdraw_limit: Optional[float] = None
    _transactions: List[TransactionRecord] = field(default_factory=list)
    _last_withdraw_date: Optional[date] = None
    _today_withdraw_total: float = 0.0

    def __post_init__(self) -> None:
        if self.kind not in VALID_ACCOUNT_KINDS:
            raise InvalidAccountTypeError(self.kind)

    @property
    def balance(self) -> float:
        return self._balance

    def _record(self, record: TransactionRecord) -> None:
        record.balance_after = self._balance
        self._transactions.append(record)

    def deposit(self, amount: float, record: TransactionRecord) -> None:
        if amount <= 0:
            raise InvalidAmountError(amount)
        self._balance += amount
        self._record(record)

    def withdraw(self, amount: float, record: TransactionRecord) -> None:
        if amount <= 0:
            raise InvalidAmountError(amount)
        if amount > self._balance:
            raise InsufficientFundsError(self.account_id, self._balance, amount)

        today = date.today()
        if today != self._last_withdraw_date:
            self._last_withdraw_date = today
            self._today_withdraw_total = 0.0

        if self._daily_withdraw_limit is not None:
            projected = self._today_withdraw_total + amount
            if projected > self._daily_withdraw_limit:
                raise DailyLimitExceededError(
                    self.account_id, self._daily_withdraw_limit, projected,
                )

        self._balance -= amount
        self._today_withdraw_total += amount
        self._record(record)

    def get_history(self) -> List[TransactionRecord]:
        return list(self._transactions)

    def set_daily_withdraw_limit(self, limit: Optional[float]) -> None:
        if limit is not None and limit < 0:
            raise InvalidAmountError(limit)
        self._daily_withdraw_limit = limit
