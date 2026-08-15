from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class Account:
    account_id: int
    owner: str
    kind: str
    balance: Decimal
    daily_withdraw_limit: Optional[Decimal] = None
    withdrawn_today: Decimal = Decimal("0.00")
    open: bool = True
    created_at: float = 0.0
    last_withdrawal_date: Optional[str] = None
