"""
Transaction data model for the banking system.
Represents a financial transaction with complete audit trail information.
"""

from typing import Optional, Dict
from decimal import Decimal
from datetime import datetime


class Transaction:
    """
    Represents a financial transaction in the banking system.

    Attributes:
        transaction_id: Unique identifier for the transaction
        account_id: Account affected by this transaction
        amount: Transaction amount (positive for deposits/credits, negative for withdrawals/debits)
        transaction_type: Type of transaction
        timestamp: When the transaction occurred
        metadata: Additional transaction context (optional)
    """

    def __init__(self, transaction_id: int, account_id: int, amount: Decimal,
                 transaction_type: str, timestamp: datetime,
                 metadata: Optional[Dict] = None):
        self.transaction_id = transaction_id
        self.account_id = account_id
        self.amount = amount
        self.transaction_type = transaction_type
        self.timestamp = timestamp
        self.metadata = metadata or {}

    def to_dict(self) -> dict:
        """Convert transaction to dictionary representation."""
        return {
            'transaction_id': self.transaction_id,
            'account_id': self.account_id,
            'amount': str(self.amount),
            'transaction_type': self.transaction_type,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }
