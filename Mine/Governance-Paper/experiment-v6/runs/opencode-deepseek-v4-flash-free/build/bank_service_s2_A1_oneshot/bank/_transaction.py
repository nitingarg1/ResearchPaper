from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime
from uuid import uuid4


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    type: str
    amount: Decimal
    timestamp: datetime
    description: str
    related_account_id: str | None = None
    idempotency_key: str | None = None

    @classmethod
    def new(
        cls,
        account_id: str,
        type_: str,
        amount: Decimal,
        description: str = "",
        related_account_id: str | None = None,
        idempotency_key: str | None = None,
        timestamp: datetime | None = None,
    ) -> "Transaction":
        return cls(
            transaction_id=uuid4().hex,
            account_id=account_id,
            type=type_,
            amount=amount,
            timestamp=timestamp or datetime.now(),
            description=description,
            related_account_id=related_account_id,
            idempotency_key=idempotency_key,
        )
