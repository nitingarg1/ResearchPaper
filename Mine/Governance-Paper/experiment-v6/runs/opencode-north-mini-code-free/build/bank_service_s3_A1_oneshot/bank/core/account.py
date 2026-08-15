"""
Domain model for bank accounts.
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import List, Optional
from uuid import uuid4


class AccountType(Enum):
    CHECKING = 'checking'
    SAVINGS = 'savings'

    @classmethod
    def from_string(cls, kind: str) -> 'AccountType':
        try:
            return cls(kind.lower())
        except ValueError:
            raise ValueError(
                f"Invalid account type '{kind}'. "
                f"Must be one of: {[t.value for t in cls]}"
            )


@dataclass
class Account:
    """Represents a bank account with balance tracking."""

    account_id: int
    owner: str
    kind: AccountType
    balance: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    daily_withdraw_limit: Optional[float] = None
    is_closed: bool = False
    daily_withdrawals_today: List[float] = field(default_factory=list)
    transactions: List[dict] = field(default_factory=list)

    def __post_init__(self):
        self._validate()

    def _validate(self):
        if not isinstance(self.owner, str) or not self.owner.strip():
            raise ValueError("Owner must be a non-empty string")

        if not isinstance(self.balance, (int, float)):
            raise ValueError("Balance must be a number")

        if self.balance < 0:
            raise ValueError("Balance cannot be negative")

        if self.kind not in AccountType:
            raise ValueError(f"Invalid account kind: {self.kind}")

        if self.daily_withdrawals_today and not all(
            isinstance(d, (int, float)) and d > 0 for d in self.daily_withdrawals_today
        ):
            raise ValueError("Daily withdrawals must be positive numbers")

    def add_transaction(self, transaction: dict):
        """Add a transaction to the account's history."""
        if self.is_closed:
            raise ValueError(f"Cannot add transaction to closed account {self.account_id}")

        transaction_id = len(self.transactions) + 1
        transaction_copy = transaction.copy()
        transaction_copy['transaction_id'] = transaction_id
        transaction_copy['timestamp'] = datetime.now().isoformat()

        self.transactions.append(transaction_copy)

    def update_balance(self, amount: float):
        """Update account balance by the given amount."""
        if self.is_closed:
            raise ValueError(f"Cannot update balance of closed account {self.account_id}")

        if amount < 0 and abs(amount) > self.balance:
            raise ValueError(f"Insufficient balance: {self.balance}, attempted withdrawal: {abs(amount)}")

        if amount > 0:
            new_balance = self.balance + amount
        else:
            new_balance = self.balance + amount

        if new_balance < 0:
            raise ValueError(f"Cannot have negative balance. Attempted withdrawal of {abs(amount)}, but only {self.balance} available")

        self.balance = new_balance
        self._add_to_daily_withdrawals(amount)

    def _add_to_daily_withdrawals(self, amount: float):
        """Track withdrawals for daily limit calculation."""
        if amount < 0:
            self.daily_withdrawals_today.append(abs(amount))

    def get_daily_withdrawals_total(self) -> float:
        """Get total withdrawals for current day."""
        return sum(self.daily_withdrawals_today)

    def can_withdraw(self, amount: float) -> bool:
        """Check if account can withdraw the specified amount."""
        if amount <= 0:
            return False

        if self.get_daily_withdrawals_total() + amount > (
            self.daily_withdraw_limit or float('inf')
        ):
            return False

        if self.balance - amount < 0:
            return False

        return True

    def close(self):
        """Mark account as closed."""
        self.is_closed = True

    def is_savings(self) -> bool:
        """Check if account is a savings account."""
        return self.kind == AccountType.SAVINGS