from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime
from typing import Optional


@dataclass
class Account:
    account_id: int
    owner: str
    kind: str
    balance: Decimal = Decimal("0.00")
    is_open: bool = True
    daily_withdraw_limit: Optional[Decimal] = None
    opened_at: datetime = field(default_factory=lambda: datetime.utcnow())


@dataclass
class TransactionRecord:
    txn_id: int
    account_id: int
    kind: str
    amount: Decimal
    balance_after: Decimal
    timestamp: datetime
    description: str
    idempotency_key: Optional[str] = None


@dataclass
class IdempotencyRecord:
    idempotency_key: str
    from_id: int
    to_id: int
    amount: Decimal
    result: None = None
