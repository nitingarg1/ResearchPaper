"""Core Account Data Model

This module defines the Account class and its basic operations, including
balance updates and account-level validation rules.
"""

import datetime
from typing import Dict, List, Optional


class Account:
    """Represents a bank account with balance tracking and transaction history."""

    def __init__(
        self,
        account_id: str,
        owner: str,
        kind: str,
        balance: float = 0.0,
        daily_withdraw_limit: Optional[float] = None,
    ):
        self.id = account_id
        self.owner = owner
        self.kind = kind
        self.balance = float(balance)
        self.daily_withdrawals: Dict[str, float] = {}
        self.is_closed = False
        self.transactions: List[Dict] = []

        if daily_withdraw_limit is None:
            self.daily_withdraw_limit = 1000.0 if kind == 'checking' else 5000.0
        else:
            self.daily_withdraw_limit = float(daily_withdraw_limit)

    def update_balance(self, amount: float):
        """Update account balance with specified amount."""
        self.balance = float(self.balance + amount)

    def add_daily_withdrawal(self, date: str, amount: float):
        """Add to daily withdrawals for the specified date."""
        if date not in self.daily_withdrawals:
            self.daily_withdrawals[date] = 0.0
        self.daily_withdrawals[date] = float(self.daily_withdrawals[date] + amount)

    def can_withdraw_today(self, amount: float) -> bool:
        """Check if specified withdrawal amount is within daily limit."""
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        current_withdrawals = self.daily_withdrawals.get(today, 0.0)
        return (current_withdrawals + amount) <= self.daily_withdraw_limit

    def get_today_withdrawals(self) -> float:
        """Get total withdrawals for today."""
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        return self.daily_withdrawals.get(today, 0.0)

    def reset_daily_withdrawals(self):
        """Reset daily withdrawals counter (called at midnight)."""
        self.daily_withdrawals = {}

    def should_reset_daily_limit(self) -> bool:
        """Check if daily limit should be reset (new day)."""
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        return today not in self.daily_withdrawals