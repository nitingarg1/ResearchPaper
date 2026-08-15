from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import uuid4


def new_account_id() -> str:
    return str(uuid4())


@dataclass
class Transaction:
    timestamp: datetime
    type: str
    amount: Decimal
    from_account: Optional[str] = None
    to_account: Optional[str] = None
    balance_after: Optional[Decimal] = None
    description: str = ""
    idempotency_key: Optional[str] = None

    def to_dict(self) -> dict:
        d: dict = {
            "timestamp": self.timestamp.isoformat(),
            "type": self.type,
            "amount": str(self.amount),
            "description": self.description,
        }
        if self.from_account is not None:
            d["from_account"] = self.from_account
        if self.to_account is not None:
            d["to_account"] = self.to_account
        if self.balance_after is not None:
            d["balance_after"] = str(self.balance_after)
        if self.idempotency_key is not None:
            d["idempotency_key"] = self.idempotency_key
        return d


@dataclass
class Account:
    account_id: str
    owner: str
    kind: str
    balance: Decimal = Decimal("0")
    daily_withdraw_limit: Optional[Decimal] = None
    transactions: list = field(default_factory=list)
    is_open: bool = True
