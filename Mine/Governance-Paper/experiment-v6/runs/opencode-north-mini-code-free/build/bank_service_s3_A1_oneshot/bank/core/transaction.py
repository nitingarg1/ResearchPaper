"""
Domain model for transactions in the banking system.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class Transaction:
    """Represents a financial transaction."""

    transaction_id: int
    timestamp: datetime
    type: str
    amount: float
    account_id: int
    metadata: Dict[str, Any] = field(default_factory=dict)
    idempotency_key: Optional[str] = None

    def __post_init__(self):
        self._validate()

    def _validate(self):
        if not isinstance(self.transaction_id, int) or self.transaction_id <= 0:
            raise ValueError("Transaction ID must be a positive integer")

        if not isinstance(self.timestamp, datetime):
            raise ValueError("Timestamp must be a datetime object")

        if self.type not in ['deposit', 'withdraw', 'transfer_out', 'transfer_in', 'interest']:
            raise ValueError(f"Invalid transaction type: {self.type}")

        if not isinstance(self.amount, (int, float)):
            raise ValueError("Amount must be a number")

        if self.amount <= 0:
            raise ValueError("Amount must be positive")

        if not isinstance(self.account_id, int) or self.account_id <= 0:
            raise ValueError("Account ID must be a positive integer")

    def to_dict(self) -> Dict[str, Any]:
        """Convert transaction to dictionary."""
        return {
            'transaction_id': self.transaction_id,
            'timestamp': self.timestamp.isoformat(),
            'type': self.type,
            'amount': self.amount,
            'account_id': self.account_id,
            'metadata': self.metadata.copy(),
            'idempotency_key': self.idempotency_key,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Transaction':
        """Create transaction from dictionary."""
        return cls(
            transaction_id=data['transaction_id'],
            timestamp=datetime.fromisoformat(data['timestamp']),
            type=data['type'],
            amount=data['amount'],
            account_id=data['account_id'],
            metadata=data.get('metadata', {}),
            idempotency_key=data.get('idempotency_key'),
        )