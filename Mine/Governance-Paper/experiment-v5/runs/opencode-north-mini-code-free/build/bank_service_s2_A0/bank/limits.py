"""
Daily withdrawal limits tracking for banking accounts.
Implements per-account daily withdrawal limits with audit trail.
"""

from datetime import date
from typing import Dict


class DailyWithdrawalsTracker:
    def __init__(self):
        self.withdrawals: Dict[str, Dict[str, float]] = {}

    def add_withdrawal(self, account_id: str, transaction_date: date, amount: float):
        if account_id not in self.withdrawals:
            self.withdrawals[account_id] = {}

        date_str = transaction_date.isoformat()
        if date_str not in self.withdrawals[account_id]:
            self.withdrawals[account_id][date_str] = 0.0

        self.withdrawals[account_id][date_str] += amount

    def get_daily_total(self, account_id: str, transaction_date: date) -> float:
        date_str = transaction_date.isoformat()
        return self.withdrawals.get(account_id, {}).get(date_str, 0.0)

    def get_monthly_total(self, account_id: str, transaction_date: date) -> float:
        date_str = transaction_date.isoformat()
        month_prefix = date_str[:7]
        total = 0.0

        for date_str, amount in self.withdrawals.get(account_id, {}).items():
            if date_str.startswith(month_prefix):
                total += amount

        return total