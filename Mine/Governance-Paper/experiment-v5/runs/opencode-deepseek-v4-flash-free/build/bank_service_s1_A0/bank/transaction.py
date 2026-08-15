from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class Transaction:
    account_id: str
    transaction_type: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    timestamp: datetime = field(default_factory=datetime.now)
    description: str = ""
    idempotency_key: Optional[str] = None
