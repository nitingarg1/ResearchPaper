from decimal import Decimal
from .errors import InsufficientFundsError, PermissionError, BalanceError
from datetime import datetime

class Limits:
    def __init__(self, accounts):
        self._accounts = accounts
        self._daily_reset_date = None

    def check_withdraw_limit(self, account_id, amount):
        today = datetime.now().date()
        if self._daily_reset_date != today:
            self._reset_daily_limits()

        account = self._accounts.get(account_id)
        daily_used = account['daily_withdraw_used']
        limit = account['daily_withdraw_limit']

        if daily_used + Decimal(str(amount)) > limit:
            raise PermissionError(f"Daily withdrawal limit exceeded for account {account_id}")

    def set_daily_limit(self, account_id, limit):
        self._accounts.set_daily_limit(account_id, limit)
        self._reset_daily_usage(account_id)

    def _reset_daily_limits(self):
        self._daily_reset_date = datetime.now().date()
        for account in self._accounts.accounts:
            self._reset_daily_usage(account['id'])

    def _reset_daily_usage(self, account_id):
        self._accounts.reset_daily_usage(account_id)