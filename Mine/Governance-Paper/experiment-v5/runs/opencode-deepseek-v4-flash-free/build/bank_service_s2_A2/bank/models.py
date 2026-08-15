from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime, date
from typing import Optional


@dataclass(frozen=True)
class Transaction:
    id: str
    account_id: str
    type: str
    amount: Decimal
    timestamp: datetime
    balance_after: Decimal
    counterparty: Optional[str] = None
    idempotency_key: Optional[str] = None


@dataclass
class Account:
    id: str
    owner: str
    kind: str
    balance: Decimal = Decimal("0")
    daily_withdraw_limit: Optional[Decimal] = None
    today_withdrawn: Decimal = Decimal("0")
    last_reset_date: date = field(default_factory=date.today)
    is_closed: bool = False
    opened_at: datetime = field(default_factory=datetime.utcnow)
    closed_at: Optional[datetime] = None
