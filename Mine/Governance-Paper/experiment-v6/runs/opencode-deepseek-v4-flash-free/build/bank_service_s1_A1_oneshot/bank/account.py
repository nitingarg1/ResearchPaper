from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional


class AccountKind(Enum):
    CHECKING = "checking"
    SAVINGS = "savings"


class AccountStatus(Enum):
    ACTIVE = "active"
    CLOSED = "closed"


@dataclass
class Account:
    account_id: int
    owner: str
    kind: AccountKind
    status: AccountStatus = AccountStatus.ACTIVE
    balance: Decimal = Decimal("0")
    daily_withdraw_limit: Optional[Decimal] = None
    opened_at: datetime = field(default_factory=datetime.utcnow)
    closed_at: Optional[datetime] = None
