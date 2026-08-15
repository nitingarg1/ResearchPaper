from decimal import Decimal
from datetime import datetime, date
from typing import List, Dict
from uuid import UUID

from bank._transaction import Transaction


class Account:
    def __init__(
        self,
        account_id: UUID,
        owner: str,
        kind: str,
        balance: Decimal = Decimal("0.00"),
        withdraw_limit: Decimal = Decimal("0.00"),
        withdraw_used: Decimal = Decimal("0.00"),
        last_withdraw_day: str = None,
        closed: bool = False,
    ):
        self.id = account_id
        self.owner = owner
        self.kind = kind
        self.balance = balance
        self.withdraw_limit = withdraw_limit
        initial_withdraw_used = Decimal(str(withdraw_used)) if withdraw_used else Decimal("0.00")
        self.withdraw_used = initial_withdraw_used
        self.last_withdraw_day = last_withdraw_day or date.today().isoformat()
        self.closed = closed
        self.history: List[Transaction] = []

    def validate_owner(self, owner: str) -> bool:
        if not owner or not isinstance(owner, str):
            return False
        if len(owner) > 100:
            return False
        return True

    def validate_kind(self, kind: str) -> bool:
        return kind in ["checking", "savings"]

    def is_same_day(self, other_date: date) -> bool:
        return self.last_withdraw_day == other_date.isoformat()

    def daily_limit_reset(self, today: date) -> bool:
        if self.last_withdraw_day != today.isoformat():
            self.withdraw_used = Decimal("0.00")
            self.last_withdraw_day = today.isoformat()
            return True
        return False

    def can_withdraw(self, amount: Decimal, today: date) -> bool:
        return not self.closed and self._check_daily_limit(amount, today)

    def _check_daily_limit(self, amount: Decimal, today: date) -> bool:
        self.daily_limit_reset(today)
        return self.withdraw_used + amount <= self.withdraw_limit