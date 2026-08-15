"""
Transaction class implementation according to SPEC.md v2.0
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, Any, Optional


class Transaction:
    """Transaction class with creation and validation according to SPEC.md"""

    def __init__(self, account_id: str, tx_type: str, amount: float,
                 balance_after: float, metadata: Optional[Dict] = None):
        self._validate_transaction_params(account_id, tx_type, amount, balance_after)

        self.id = str(uuid.uuid4())
        self.account_id = account_id
        self.type = tx_type
        self.amount = Decimal(str(amount))
        self.balance_after = Decimal(str(balance_after))
        self.timestamp = datetime.now(timezone.utc)
        self.metadata = metadata or {}

    def _validate_transaction_params(self, account_id: str, tx_type: str,
                                   amount: float, balance_after: float):
        if not isinstance(account_id, str) or not account_id.strip():
            raise ValueError("Account ID must be a non-empty string")

        valid_types = ['deposit', 'withdraw', 'transfer_in', 'transfer_out', 'interest']
        if tx_type not in valid_types:
            raise ValueError(f"Transaction type must be one of: {valid_types}")

        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise ValueError("Transaction amount must be positive")
        except (ValueError, Exception):
            raise ValueError("Transaction amount must be a valid positive number")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'account_id': self.account_id,
            'type': self.type,
            'amount': float(self.amount),
            'balance_after': float(self.balance_after),
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata
        }
