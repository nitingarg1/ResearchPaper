from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional


@dataclass
class Account:
    account_id: int
    owner: str
    kind: str  # 'checking' or 'savings'
    balance: Decimal = Decimal(0)
    created_at: datetime = field(default_factory=datetime.utcnow)
    closed_at: Optional[datetime] = None
    daily_withdraw_limit: Optional[Decimal] = None
    withdrawn_today: Decimal = Decimal(0)
    withdraw_reset_date: date = field(default_factory=date.today)

    @property
    def is_closed(self) -> bool:
        return self.closed_at is not None
