from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from bank._account import Account
from bank._errors import DailyLimitExceededError


class DailyWithdrawLimitManager:
    @staticmethod
    def reset_if_needed(account: Account) -> None:
        today = datetime.now(timezone.utc).date()
        if account.last_reset_date != today:
            account.daily_withdrawn_today = Decimal('0.00')
            account.last_reset_date = today

    @staticmethod
    def check_and_update(account: Account, amount: Decimal) -> None:
        DailyWithdrawLimitManager.reset_if_needed(account)
        if account.daily_withdraw_limit is not None:
            if account.daily_withdrawn_today + amount > account.daily_withdraw_limit:
                raise DailyLimitExceededError(
                    f"Daily withdrawal limit of {account.daily_withdraw_limit} exceeded",
                )
        account.daily_withdrawn_today += amount
