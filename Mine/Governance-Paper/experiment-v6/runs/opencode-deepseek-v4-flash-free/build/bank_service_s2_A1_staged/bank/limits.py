from datetime import datetime
from decimal import Decimal, ROUND_HALF_EVEN
from .errors import DailyLimitExceededError, InvalidAmountError


class Limits:
    def __init__(self, engine, audit):
        self._engine = engine
        self._audit = audit

    def set_daily_withdraw_limit(self, account_id: int, limit):
        account = self._engine._accounts[account_id]
        if limit is None:
            account.daily_withdraw_limit = None
            return
        if isinstance(limit, float):
            limit = Decimal(repr(limit))
        elif not isinstance(limit, Decimal):
            try:
                limit = Decimal(str(limit))
            except Exception:
                raise InvalidAmountError(f"Cannot convert limit {limit!r} to Decimal")
        if limit <= 0:
            raise InvalidAmountError(f"Daily withdrawal limit must be positive, got {limit}")
        qlimit = limit.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        account.daily_withdraw_limit = qlimit

    def check_daily_limit(self, account_id: int, amount: Decimal):
        account = self._engine._accounts[account_id]
        if account.daily_withdraw_limit is None:
            return
        today = datetime.utcnow().strftime("%Y-%m-%d")
        tracker = self._engine._daily_withdraw_tracker
        if account_id not in tracker:
            tracker[account_id] = {}
        today_so_far = tracker[account_id].get(today, Decimal("0.00"))
        if today_so_far + amount > account.daily_withdraw_limit:
            raise DailyLimitExceededError(
                f"Daily withdrawal limit of {account.daily_withdraw_limit} "
                f"would be exceeded: {today_so_far} already withdrawn"
            )

    def record_withdrawal(self, account_id: int, amount: Decimal):
        today = datetime.utcnow().strftime("%Y-%m-%d")
        tracker = self._engine._daily_withdraw_tracker
        if account_id not in tracker:
            tracker[account_id] = {}
        if today not in tracker[account_id]:
            tracker[account_id][today] = Decimal("0.00")
        tracker[account_id][today] += amount
