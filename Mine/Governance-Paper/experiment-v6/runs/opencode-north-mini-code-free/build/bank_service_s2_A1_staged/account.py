"""
Account class implementation according to SPEC.md v2.0
"""

import uuid
from datetime import datetime, date, timezone
from decimal import Decimal, InvalidOperation
from typing import Dict, Optional


class Account:
    """Account class with validation and state management according to SPEC.md"""

    def __init__(self, owner: str, account_type: str, initial_balance: float = 0.0):
        self._validate_account_params(owner, account_type, initial_balance)

        self.id = str(uuid.uuid4())
        self.owner = owner
        self.type = account_type.lower()
        self.balance = Decimal(str(initial_balance))
        self.created_at = datetime.now(timezone.utc)
        self.status = 'active'

        self.daily_withdrawals = 0
        self.daily_withdrawn = Decimal('0')
        self._original_daily_limit = None
        if self.type == 'checking':
            self.daily_limit = Decimal('10000')
            self.per_transaction_limit = Decimal('2500')
            self._original_daily_limit = Decimal('10000')
        else:
            self.daily_limit = Decimal('2500')
            self.per_transaction_limit = Decimal('500')
            self._original_daily_limit = Decimal('2500')

    def _validate_account_params(self, owner: str, account_type: str, initial_balance: float):
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("Owner must be a non-empty string")

        if len(owner) > 100:
            raise ValueError("Owner name must be 100 characters or less")

        if not owner.replace(' ', '').isalnum():
            raise ValueError("Owner name can only contain alphanumeric characters and spaces")

        account_type_lower = account_type.lower()
        if account_type_lower not in ['checking', 'savings']:
            raise ValueError("Account type must be 'checking' or 'savings'")

        try:
            Decimal(str(initial_balance))
        except (ValueError, InvalidOperation):
            raise ValueError("Initial balance must be a valid number")

    def can_withdraw(self, amount: float) -> bool:
        if self.status != 'active':
            return False

        amount_decimal = Decimal(str(amount))

        if amount_decimal <= 0:
            return False

        if self.balance < amount_decimal:
            return False

        if amount_decimal > self.per_transaction_limit:
            return False

        if self.daily_withdrawn + amount_decimal > self.daily_limit:
            return False

        return True

    def withdraw(self, amount: float, transaction_date: date) -> Decimal:
        if not self.can_withdraw(amount):
            return None

        amount_decimal = Decimal(str(amount))

        if transaction_date > self.created_at.date():
            self.daily_withdrawals = 0
            self.daily_withdrawn = Decimal('0')

        self.balance -= amount_decimal
        self.daily_withdrawals += 1
        self.daily_withdrawn += amount_decimal

        return self.balance

    def deposit(self, amount: float, transaction_date: date) -> Decimal:
        if self.status != 'active':
            return None

        amount_decimal = Decimal(str(amount))

        if amount_decimal <= 0:
            return None

        if transaction_date > self.created_at.date():
            self.daily_withdrawals = 0
            self.daily_withdrawn = Decimal('0')

        self.balance += amount_decimal

        return self.balance

    def update_daily_limit(self, new_limit: float) -> Decimal:
        if self.status != 'active':
            return None

        new_limit_decimal = Decimal(str(new_limit))

        if new_limit_decimal <= 0:
            raise ValueError("Daily limit must be positive")

        if self.type == 'savings' and new_limit_decimal > Decimal('2500'):
            raise ValueError("Savings account daily limit cannot exceed 2500")

        if self.type == 'checking' and new_limit_decimal < self._original_daily_limit:
            raise ValueError("Checking account daily limit cannot be reduced below original value")

        self.daily_limit = new_limit_decimal
        return self.daily_limit

    def close(self) -> bool:
        if self.status != 'active':
            return False

        if self.balance != Decimal('0'):
            return False

        if self.daily_withdrawals > 0:
            return False

        self.status = 'closed'
        return True

    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'owner': self.owner,
            'type': self.type,
            'balance': float(self.balance),
            'created_at': self.created_at.isoformat(),
            'status': self.status,
            'daily_withdrawals': self.daily_withdrawals,
            'daily_withdrawn': float(self.daily_withdrawn),
            'daily_limit': float(self.daily_limit)
        }
