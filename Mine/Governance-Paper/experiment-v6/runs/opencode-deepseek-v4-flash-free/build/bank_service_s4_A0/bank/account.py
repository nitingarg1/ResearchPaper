from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class Transaction:
    id: str
    account_id: str
    type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    timestamp: datetime
    description: str = ''
    idempotency_key: Optional[str] = None


class Account:
    def __init__(self, account_id: str, owner: str, kind: str) -> None:
        self.account_id = account_id
        self.owner = owner
        self.kind = kind
        self.balance: Decimal = Decimal('0')
        self.transactions: list[Transaction] = []
        self.daily_withdraw_limit: Optional[Decimal] = None
        self.is_open: bool = True
        self.created_at: datetime = datetime.now(timezone.utc)
