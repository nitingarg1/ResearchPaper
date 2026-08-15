"""Transaction management for audit trail."""

import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Transaction:
    """Represents a financial transaction."""

    id: str
    transaction_type: str
    account_id: str
    amount: float
    timestamp: datetime
    notes: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.transaction_type,
            "account_id": self.account_id,
            "amount": self.amount,
            "timestamp": self.timestamp.isoformat(),
            "notes": self.notes
        }


def create_transaction(transaction_type: str, account_id: str, amount: float, notes: Optional[str] = None) -> Transaction:
    return Transaction(
        id=str(uuid.uuid4()),
        transaction_type=transaction_type,
        account_id=account_id,
        amount=amount,
        timestamp=datetime.now(),
        notes=notes
    )
