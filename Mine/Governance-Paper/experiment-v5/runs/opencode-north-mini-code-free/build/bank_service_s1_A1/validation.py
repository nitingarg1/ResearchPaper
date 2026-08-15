"""
Validation and error handling for the banking system.
Handles parameter validation and business rule enforcement.
"""

from typing import Set
from decimal import Decimal


class ValidationError(ValueError):
    """Base class for validation errors."""
    pass


class AccountError(KeyError):
    """Error for invalid account operations."""
    pass


class Validation:
    """
    Handles validation for banking operations.
    Ensures all inputs meet business rules and constraints.
    """

    @staticmethod
    def validate_account_id(account_id: int):
        """Validate account ID is a positive integer."""
        if not isinstance(account_id, int) or account_id <= 0:
            raise AccountError(f"Invalid account_id: {account_id}. Must be a positive integer")

    @staticmethod
    def validate_amount(amount: Decimal, min_positive: bool = True):
        """Validate transaction amount."""
        if not isinstance(amount, Decimal):
            try:
                amount = Decimal(amount)
            except Exception:
                raise ValidationError(f"Invalid amount type: {type(amount)}")

        if amount <= 0:
            if min_positive:
                raise ValidationError(f"Amount must be positive: {amount}")
            else:
                raise ValidationError(f"Amount cannot be zero or negative: {amount}")

        if amount > Decimal('999999999999.99'):
            raise ValidationError(f"Amount too large: {amount}")

    @staticmethod
    def validate_owner(owner: str):
        """Validate account owner name."""
        if not isinstance(owner, str):
            raise ValidationError(f"Owner must be a string, got {type(owner)}")
        if not owner.strip():
            raise ValidationError("Owner cannot be empty or whitespace")
        if len(owner) > 100:
            raise ValidationError(f"Owner name too long (max 100 chars): '{owner}'")

    @staticmethod
    def validate_account_kind(kind: str):
        """Validate account type."""
        valid_kinds = {'checking', 'savings'}
        if kind not in valid_kinds:
            raise ValidationError(f"Invalid account kind: '{kind}'. Must be 'checking' or 'savings'")

    @staticmethod
    def validate_daily_limit(limit: Decimal):
        """Validate daily withdrawal limit."""
        if not isinstance(limit, Decimal):
            try:
                limit = Decimal(limit)
            except Exception:
                raise ValidationError(f"Invalid limit type: {type(limit)}")

        if limit < 0:
            raise ValidationError(f"Daily withdrawal limit cannot be negative: {limit}")

    @staticmethod
    def validate_rate(rate: Decimal):
        """Validate interest rate."""
        if not isinstance(rate, Decimal):
            try:
                rate = Decimal(rate)
            except Exception:
                raise ValidationError(f"Invalid rate type: {type(rate)}")

        if rate < 0:
            raise ValidationError(f"Interest rate cannot be negative: {rate}")
        if rate > Decimal('1.0'):
            raise ValidationError(f"Interest rate too high: {rate}")

    @staticmethod
    def validate_not_same_account(from_id: int, to_id: int):
        """Validate that accounts are different."""
        if from_id == to_id:
            raise ValidationError("Cannot transfer to/from the same account")

    @staticmethod
    def validate_idempotency_key(key: str):
        """Validate idempotency key format."""
        if not isinstance(key, str):
            raise ValidationError(f"Idempotency key must be a string, got {type(key)}")
        if not key.strip():
            raise ValidationError("Idempotency key cannot be empty")
        if len(key) > 100:
            raise ValidationError(f"Idempotency key too long (max 100 chars): '{key}'")

    @staticmethod
    def combine_errors(errors: Set[Exception]) -> str:
        """Combine multiple validation errors into a single message."""
        return ", ".join(str(e) for e in errors)
