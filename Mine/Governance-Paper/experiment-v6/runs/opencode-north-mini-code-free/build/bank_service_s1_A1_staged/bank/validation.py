"""Validation Rules and Business Logic Checks

This module contains all validation functions for the banking system,
centralizing business rule checking and providing consistent error messages.
"""

import datetime
from typing import Dict


class ValidationError(ValueError):
    """Custom exception for validation errors."""

    pass


class Validation:
    """Centralizes validation rules and business logic checks."""

    def __init__(self):
        pass

    @staticmethod
    def is_non_empty_string(value: str, field_name: str = 'value') -> None:
        """Validate that a value is a non-empty string.

        Args:
            value: The value to validate
            field_name: Name of the field for error messages

        Raises:
            ValidationError: If value is not a non-empty string
        """
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(f"{field_name} must be a non-empty string")

    @staticmethod
    def is_valid_kind(kind: str) -> None:
        """Validate that kind is either 'checking' or 'savings'.

        Args:
            kind: The account kind to validate

        Raises:
            ValidationError: If kind is not 'checking' or 'savings'
        """
        if kind not in ('checking', 'savings'):
            raise ValidationError("kind must be either 'checking' or 'savings'")

    @staticmethod
    def is_positive_amount(amount: float, field_name: str = 'amount') -> None:
        """Validate that an amount is positive.

        Args:
            amount: The amount to validate
            field_name: Name of the field for error messages

        Raises:
            ValidationError: If amount is not positive
        """
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValidationError(f"{field_name} must be a positive number")

    @staticmethod
    def account_exists(accounts: Dict[str, 'Account'], account_id: str) -> None:
        """Validate that an account exists.

        Args:
            accounts: Dictionary of all accounts
            account_id: Account identifier to validate

        Raises:
            ValidationError: If account doesn't exist
        """
        if account_id not in accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

    @staticmethod
    def account_not_closed(account: 'Account') -> None:
        """Validate that an account is not closed.

        Args:
            account: Account object to validate

        Raises:
            ValidationError: If account is closed
        """
        if account.is_closed:
            raise ValidationError(f"Account '{account.id}' is closed")

    @staticmethod
    def has_sufficient_balance(account: 'Account', amount: float) -> None:
        """Validate that an account has sufficient balance.

        Args:
            account: Account object to validate
            amount: Amount to withdraw

        Raises:
            ValidationError: If account has insufficient balance
        """
        if account.balance < amount:
            raise ValidationError(
                f"Insufficient funds in account '{account.id}'. "
                f"Available: {account.balance}, Requested: {amount}"
            )

    @staticmethod
    def daily_limit_not_exceeded(account: 'Account', amount: float) -> None:
        """Validate that daily withdrawal limit is not exceeded.

        Args:
            account: Account object to validate
            amount: Withdrawal amount

        Raises:
            ValidationError: If daily limit would be exceeded
        """
        if not account.can_withdraw_today(amount):
            today_withdrawals = account.get_today_withdrawals()
            raise ValidationError(
                f"Daily withdrawal limit exceeded in account '{account.id}'. "
                f"Current limit: {account.daily_withdraw_limit}, "
                f"Today's withdrawals: {today_withdrawals}, "
                f"Attempted: {amount}"
            )

    @staticmethod
    def is_different_account(account_id1: str, account_id2: str) -> None:
        """Validate that two account IDs are different.

        Args:
            account_id1: First account ID
            account_id2: Second account ID

        Raises:
            ValidationError: If account IDs are the same
        """
        if account_id1 == account_id2:
            raise ValidationError("Cannot transfer between the same account")

    @staticmethod
    def idempotency_key_valid(
        transaction_manager, idempotency_key: str, from_id: str, to_id: str, amount: float
    ) -> None:
        """Validate idempotency key for transfer operations.

        Args:
            transaction_manager: TransactionManager instance
            idempotency_key: Key to validate
            from_id: Source account ID
            to_id: Destination account ID
            amount: Transfer amount

        Raises:
            ValidationError: If idempotency key is invalid or already used
        """
        if not idempotency_key:
            return

        if transaction_manager._is_idempotent(idempotency_key):
            raise ValidationError(f"Idempotency key '{idempotency_key}' already used")

        if transaction_manager.can_reuse_idempotency_key(idempotency_key):
            return

        key_data = transaction_manager.idempotency_keys.get(idempotency_key)
        if not key_data:
            return

        existing_from = key_data['account_id']
        existing_to = key_data['counterparty_account_id']
        existing_amount = key_data['amount']

        if existing_from != from_id or existing_to != to_id or existing_amount != amount:
            raise ValidationError(
                f"Idempotency key '{idempotency_key}' conflicts with "
                f"a previous transfer from '{existing_from}' to '{existing_to}' "
                f"for amount {existing_amount}"
            )

    @staticmethod
    def is_savings_account(account: 'Account') -> None:
        """Validate that account is a savings account.

        Args:
            account: Account object to validate

        Raises:
            ValidationError: If account is not savings
        """
        if account.kind != 'savings':
            raise ValidationError(f"Account '{account.id}' is not a savings account")

    @staticmethod
    def is_positive_rate(rate: float) -> None:
        """Validate that an interest rate is positive.

        Args:
            rate: Interest rate to validate

        Raises:
            ValidationError: If rate is not positive
        """
        if not isinstance(rate, (int, float)) or rate < 0:
            raise ValidationError("Interest rate must be positive")

    @staticmethod
    def is_zero_balance(account: 'Account') -> None:
        """Validate that account balance is exactly 0.

        Args:
            account: Account object to validate

        Raises:
            ValidationError: If balance is not 0
        """
        if abs(account.balance) > 0.01:
            raise ValidationError(
                f"Cannot close account '{account.id}' with non-zero balance: {account.balance}"
            )

    @staticmethod
    def has_no_today_transactions(account: 'Account') -> None:
        """Validate that account has no transactions from today.

        Args:
            account: Account object to validate

        Raises:
            ValidationError: If account has transactions from today
        """
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        for transaction in account.transactions:
            if transaction['timestamp'].startswith(today):
                raise ValidationError(
                    f"Cannot close account '{account.id}' with transactions from today"
                )

    @staticmethod
    def is_positive_limit(limit: float) -> None:
        """Validate that a daily withdrawal limit is positive.

        Args:
            limit: Daily withdrawal limit to validate

        Raises:
            ValidationError: If limit is not positive
        """
        if not isinstance(limit, (int, float)) or limit <= 0:
            raise ValidationError("Daily withdrawal limit must be positive")

    @staticmethod
    def can_reduce_daily_limit(account: 'Account', new_limit: float) -> None:
        """Validate that reducing daily limit doesn't violate current withdrawals.

        Args:
            account: Account object to validate
            new_limit: New daily withdrawal limit

        Raises:
            ValidationError: If reducing limit and current withdrawals exceed new limit
        """
        if new_limit < account.daily_withdraw_limit:
            today_withdrawals = account.get_today_withdrawals()
            if today_withdrawals > new_limit:
                raise ValidationError(
                    f"Cannot reduce daily limit below current withdrawals. "
                    f"Current: {today_withdrawals}, New limit: {new_limit}"
                )

    @staticmethod
    def generate_account_id(timestamp: datetime.datetime, sequence: int) -> str:
        """Generate account ID using format 'acc_{timestamp}_{sequential}'.

        Args:
            timestamp: Creation timestamp
            sequence: Sequential number

        Returns:
            Generated account ID string
        """
        timestamp_str = timestamp.strftime('%Y%m%d_%H%M%S')
        return f"acc_{timestamp_str}_{sequence}"

    @staticmethod
    def round_currency(amount: float) -> float:
        """Round currency amount to 2 decimal places.

        Args:
            amount: Amount to round

        Returns:
            Rounded amount
        """
        return round(amount, 2)