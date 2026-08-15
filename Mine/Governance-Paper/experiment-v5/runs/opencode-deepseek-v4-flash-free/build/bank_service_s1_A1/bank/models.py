from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime
from uuid import uuid4
from typing import Optional


@dataclass
class Account:
    account_id: str = field(default_factory=lambda: str(uuid4()))
    owner: str = ""
    kind: str = "checking"
    balance: Decimal = Decimal("0")
    created_at: datetime = field(default_factory=datetime.utcnow)
    closed: bool = False
    daily_withdraw_limit: Optional[Decimal] = None
    daily_withdrawn_today: Decimal = Decimal("0")
    daily_withdraw_date: Optional[str] = None


@dataclass
class Transaction:
    transaction_id: str = field(default_factory=lambda: str(uuid4()))
    account_id: str = ""
    type: str = ""
    amount: Decimal = Decimal("0")
    balance_before: Decimal = Decimal("0")
    balance_after: Decimal = Decimal("0")
    timestamp: datetime = field(default_factory=datetime.utcnow)
    description: str = ""
    idempotency_key: Optional[str] = None
