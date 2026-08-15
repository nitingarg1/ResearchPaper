from decimal import Decimal
from datetime import datetime
from typing import Optional, Union
from uuid import UUID


class Transaction:
    def __init__(
        self,
        transaction_id: UUID,
        timestamp: datetime,
        type: str,
        amount: Decimal,
        from_account_id: Optional[UUID],
        to_account_id: Optional[UUID],
        status: str = "pending",
        idempotency_key: Optional[str] = None,
        metadata: Optional[dict] = None,
    ):
        self.id = transaction_id
        self.timestamp = timestamp
        self.type = type
        self.amount = amount
        self.from_account_id = from_account_id
        self.to_account_id = to_account_id
        self.status = status
        self.idempotency_key = idempotency_key
        self.metadata = metadata or {}