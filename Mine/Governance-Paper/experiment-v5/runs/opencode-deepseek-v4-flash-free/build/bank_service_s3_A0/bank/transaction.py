from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class TransactionRecord:
    transaction_id: str
    timestamp: datetime
    type: str
    amount: float
    description: str = ""
    balance_after: Optional[float] = None
