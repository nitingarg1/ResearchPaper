from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime, date
from uuid import uuid4


@dataclass
class Account:
    owner: str
    kind: str
    account_id: str = field(default_factory=lambda: uuid4().hex)
    balance: Decimal = Decimal("0.00")
    daily_withdraw_limit: Decimal | None = None
    withdrawn_today: Decimal = Decimal("0.00")
    last_withdraw_reset_date: date | None = None
    is_open: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    closed_at: datetime | None = None

    def reset_daily_withdraw_if_needed(self) -> None:
        today = date.today()
        if self.last_withdraw_reset_date != today:
            self.withdrawn_today = Decimal("0.00")
            self.last_withdraw_reset_date = today

    def check_daily_withdraw_limit(self, amount: Decimal) -> None:
        if self.daily_withdraw_limit is None:
            return
        self.reset_daily_withdraw_if_needed()
        projected = self.withdrawn_today + amount
        if projected > self.daily_withdraw_limit:
            from ._exceptions import DailyWithdrawLimitExceededError

            raise DailyWithdrawLimitExceededError(
                f"Withdrawing {amount} would exceed daily limit "
                f"of {self.daily_withdraw_limit} (already withdrawn "
                f"{self.withdrawn_today} today)"
            )
