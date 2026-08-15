"""
Account data model for the banking system.
Represents a bank account with state and validation logic.
"""

from typing import Optional
from decimal import Decimal


class Account:
    """
    Represents a bank account with balance tracking and validation.

    Attributes:
        account_id: Unique identifier for the account
        owner: Name of the account owner
        kind: Account type ('checking' or 'savings')
        balance: Current account balance
        daily_withdraw_limit: Optional daily withdrawal limit
    """

    def __init__(self, account_id: int, owner: str, kind: str,
                 initial_balance: Decimal = Decimal('0')):
        self.account_id = account_id
        self.owner = owner
        self.kind = kind
        self.balance = initial_balance
        self.daily_withdraw_limit: Optional[Decimal] = None
        self._daily_withdrawals: Decimal = Decimal('0')

    def validate_sufficient_funds(self, amount: Decimal):
        """Validate that account has sufficient funds for withdrawal."""
        if amount <= 0:
            raise ValueError(f"Amount must be positive, got {amount}")
        if self.balance < amount:
            raise ValueError(
                f"Insufficient funds: balance={self.balance}, requested={amount}"
            )

    def validate_daily_withdraw_limit(self, amount: Decimal):
        """Validate that account hasn't exceeded daily withdrawal limit."""
        if self.daily_withdraw_limit is not None:
            if self._daily_withdrawals + amount > self.daily_withdraw_limit:
                raise ValueError(
                    f"Daily withdrawal limit exceeded: "
                    f"used={self._daily_withdrawals}, "
                    f"requested={amount}, "
                    f"limit={self.daily_withdraw_limit}"
                )

    def record_withdrawal(self, amount: Decimal):
        """Record a withdrawal for daily limit tracking."""
        self._daily_withdrawals += amount

    def reset_daily_withdrawals(self):
        """Reset daily withdrawal counter."""
        self._daily_withdrawals = Decimal('0')

    def to_dict(self) -> dict:
        """Convert account to dictionary representation."""
        return {
            'account_id': self.account_id,
            'owner': self.owner,
            'kind': self.kind,
            'balance': str(self.balance),
            'daily_withdraw_limit': str(self.daily_withdraw_limit) if self.daily_withdraw_limit is not None else None
        }
