from dataclasses import dataclass, field
from decimal import Decimal
from datetime import date
from typing import Optional


@dataclass
class Account:
    account_id: int
    owner: str
    kind: str
    balance: Decimal = Decimal("0")
    is_open: bool = True
    daily_withdraw_limit: Optional[Decimal] = None
    _today_date: Optional[date] = None
    _today_withdrawn: Decimal = Decimal("0")
