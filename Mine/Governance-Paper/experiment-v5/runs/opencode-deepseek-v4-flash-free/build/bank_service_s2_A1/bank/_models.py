from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Account:
    """Internal representation of a single bank account."""
    account_id: int
    owner: str
    kind: str
    balance: float = 0.0
    daily_withdraw_limit: Optional[float] = None
    daily_withdrawn_today: float = 0.0
    daily_limit_date: str = ""
    is_open: bool = True
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Transaction:
    """Immutable record of a single financial event on an account."""
    transaction_id: int
    account_id: int
    type: str
    amount: float
    before_balance: float
    after_balance: float
    timestamp: datetime = field(default_factory=datetime.now)
    description: str = ""
    idempotency_key: Optional[str] = None
