from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class Transaction:
    txn_id: int
    account_id: int
    type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    timestamp: float
    description: str
    idempotency_key: Optional[str] = None
