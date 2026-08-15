from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional


@dataclass
class TransactionRecord:
    transaction_id: str
    account_id: str
    type: str
    amount: Decimal
    balance_after: Decimal
    timestamp: datetime
    description: Optional[str] = None
    reference_id: Optional[str] = None

    def __repr__(self) -> str:
        return (
            f"TransactionRecord(id={self.transaction_id[:8]}, "
            f"account={self.account_id[:8]}, "
            f"type={self.type}, "
            f"amount={self.amount}, "
            f"balance_after={self.balance_after})"
        )
