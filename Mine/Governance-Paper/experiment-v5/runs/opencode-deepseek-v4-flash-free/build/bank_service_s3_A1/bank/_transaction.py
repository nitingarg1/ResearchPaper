from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class TransactionRecord:
    id: int
    account_id: int
    type: str
    amount: Decimal
    balance_snapshot: Decimal
    timestamp: datetime
    description: str
    related_account_id: Optional[int] = None
    idempotency_key: Optional[str] = None


@dataclass
class IdempotencyRecord:
    idempotency_key: str
    from_id: int
    to_id: int
    amount: Decimal
    from_new_balance: Decimal
    to_new_balance: Decimal
    timestamp: datetime
