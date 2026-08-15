from datetime import date
from decimal import Decimal
from typing import List, Optional

from .transaction import Transaction


class Account:
    def __init__(self, account_id: str, owner: str, kind: str):
        self.account_id = account_id
        self.owner = owner
        self.kind = kind
        self.balance: Decimal = Decimal("0")
        self.transactions: List[Transaction] = []
        self.daily_withdraw_limit: Optional[Decimal] = None
        self.daily_withdrawn_today: Decimal = Decimal("0")
        self.last_withdrawal_date: Optional[date] = None
        self.is_open: bool = True

    def reset_daily_if_needed(self) -> None:
        today = date.today()
        if self.last_withdrawal_date is None or self.last_withdrawal_date != today:
            self.daily_withdrawn_today = Decimal("0")
            self.last_withdrawal_date = today

    def close(self) -> None:
        self.is_open = False
