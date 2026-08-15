from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bank._account import Transaction


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _today() -> date:
    return _utcnow().date()


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    timestamp: datetime
    counterparty_id: str | None = None
    idempotency_key: str | None = None
    description: str | None = None


@dataclass
class Account:
    account_id: str
    owner: str
    kind: str
    balance: Decimal = Decimal('0.00')
    transactions: list[Transaction] = field(default_factory=list)
    daily_withdraw_limit: Decimal | None = None
    daily_withdrawn_today: Decimal = Decimal('0.00')
    last_reset_date: date = field(default_factory=_today)
    is_closed: bool = False
    opened_at: datetime = field(default_factory=_utcnow)
    closed_at: datetime | None = None
