from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class Transaction:
    timestamp: datetime
    txn_type: str
    amount: Decimal
    balance_after: Decimal
    description: str = ""
    idempotency_key: Optional[str] = None
