from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4


class Transaction:
    def __init__(self, account_id, txn_type, amount, description=None):
        self.transaction_id = str(uuid4())
        self.account_id = account_id
        self.type = txn_type
        self.amount = amount
        self.timestamp = datetime.now(timezone.utc)
        self.description = description

    def to_dict(self):
        return {
            "transaction_id": self.transaction_id,
            "account_id": self.account_id,
            "type": self.type,
            "amount": self.amount,
            "timestamp": self.timestamp.isoformat(),
            "description": self.description,
        }

    def __repr__(self):
        return (
            f"Transaction({self.transaction_id[:8]}..., "
            f"type={self.type}, amount={self.amount})"
        )
