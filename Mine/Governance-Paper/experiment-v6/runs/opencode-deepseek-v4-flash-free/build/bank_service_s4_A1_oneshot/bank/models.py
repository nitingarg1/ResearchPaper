from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Optional
from uuid import uuid4

from bank.constants import AccountType, DEFAULT_DAILY_WITHDRAW_LIMIT, TransactionType


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _today() -> date:
    return _now().date()


@dataclass
class Account:
    owner: str
    kind: AccountType
    account_id: str = field(default_factory=lambda: str(uuid4()))
    balance: Decimal = Decimal("0")
    daily_withdraw_limit: Decimal = DEFAULT_DAILY_WITHDRAW_LIMIT
    daily_withdrawn: Decimal = Decimal("0")
    daily_date: date = field(default_factory=_today)
    is_open: bool = True
    created_at: datetime = field(default_factory=_now)
    closed_at: Optional[datetime] = None


@dataclass
class Transaction:
    account_id: str
    type: TransactionType
    amount: Decimal
    balance_after: Decimal
    description: str
    transaction_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=_now)
    idempotency_key: Optional[str] = None
    related_account_id: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "transaction_id": self.transaction_id,
            "account_id": self.account_id,
            "type": self.type.value,
            "amount": self.amount,
            "timestamp": self.timestamp,
            "balance_after": self.balance_after,
            "description": self.description,
            "idempotency_key": self.idempotency_key,
            "related_account_id": self.related_account_id,
        }
