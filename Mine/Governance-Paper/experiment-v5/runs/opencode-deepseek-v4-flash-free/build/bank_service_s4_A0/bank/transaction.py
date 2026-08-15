import uuid
from datetime import datetime, timezone


class Transaction:
    __slots__ = (
        'txn_id', 'timestamp', 'txn_type', 'amount',
        'balance_after', 'account_id', 'counterparty',
        'description', 'idempotency_key',
    )

    def __init__(self, txn_type, amount, balance_after, account_id,
                 counterparty=None, description=None, idempotency_key=None):
        self.txn_id = str(uuid.uuid4())
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.txn_type = txn_type
        self.amount = amount
        self.balance_after = balance_after
        self.account_id = account_id
        self.counterparty = counterparty
        self.description = description
        self.idempotency_key = idempotency_key

    def to_dict(self):
        return {
            'id': self.txn_id,
            'timestamp': self.timestamp,
            'type': self.txn_type,
            'amount': self.amount,
            'balance_after': self.balance_after,
            'account_id': self.account_id,
            'counterparty': self.counterparty,
            'description': self.description,
            'idempotency_key': self.idempotency_key,
        }
