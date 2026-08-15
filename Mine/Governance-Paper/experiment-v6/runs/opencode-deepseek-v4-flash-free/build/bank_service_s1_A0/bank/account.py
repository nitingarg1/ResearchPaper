from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Optional, List

from .transaction import Transaction


@dataclass
class Account:
    account_id: int
    owner: str
    kind: str
    balance: Decimal = Decimal("0")
    daily_withdraw_limit: Optional[Decimal] = None
    daily_withdrawn: Decimal = Decimal("0")
    daily_withdrawn_date: date = field(default_factory=date.today)
    is_closed: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    closed_at: Optional[datetime] = None
    transactions: List[Transaction] = field(default_factory=list)
    next_txn_id: int = field(default=1, init=False, repr=False)
