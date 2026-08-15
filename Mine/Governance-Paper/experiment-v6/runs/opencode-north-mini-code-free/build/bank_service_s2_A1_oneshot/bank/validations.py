"""
Validation functions for banking operations.

Centralized validation logic to ensure data integrity and business rules.
"""

from typing import Optional
from .exceptions import *


class ValidationError(ValueError):
    """Base validation error."""

    pass


def validate_positive_amount(amount, account_id, field_name="amount"):
    """Validate that amount is positive."""
    if not isinstance(amount, (int, float)):
        raise InvalidAmountError(
            f"{field_name} must be a number", account_id, amount
        )
    if amount <= 0:
        raise InvalidAmountError(
            f"{field_name} must be positive", account_id, amount
        )


def validate_non_zero_amount(amount, account_id, field_name="amount"):
    """Validate that amount is not zero."""
    validate_positive_amount(amount, account_id, field_name)


def validate_account_exists(account_id, database, error_context=None):
    """Validate that an account exists."""
    if account_id not in database.get_account_ids():
        context = f" ({error_context})" if error_context else ""
        raise AccountNotFoundError(
            f"Account {account_id} not found{context}", account_id
        )


def validate_account_not_closed(account_id, account, error_context=None):
    """Validate that an account is not closed."""
    if account.is_closed:
        context = f" ({error_context})" if error_context else ""
        raise AccountClosedError(
            f"Account {account_id} is closed{context}", account_id
        )


def validate_amount_sufficient(account_id, account_balance, amount):
    """Validate that an account has sufficient funds."""
    if account_balance < amount - 0.01:
        raise InsufficientFundsError(
            f"Insufficient funds. Balance: {account_balance}, amount: {amount}",
            account_id,
            account_balance,
            amount,
        )


def validate_daily_limit(account_id, current_daily, amount, limit):
    """Validate that withdrawal amount is within daily limit."""
    if current_daily + amount > limit + 0.01:
        raise LimitExceededError(
            f"Daily limit exceeded. Current daily: {current_daily}, amount: {amount}, limit: {limit}",
            account_id,
            current_daily,
            amount,
            limit,
        )


def validate_idempotency_key(idempotency_key, database):
    """Validate that an idempotency_key is unique."""
    if idempotency_key and database.is_duplicate_idempotency_key(idempotency_key):
        raise DuplicateIdempotencyError(
            f"Idempotency key already used: {idempotency_key}",
            idempotency_key,
            database.get_transaction_id_for_idempotency_key(idempotency_key),
        )


def validate_kind(kind):
    """Validate account kind."""
    if kind not in {"checking", "savings"}:
        raise InvalidAccountError(
            f"Invalid kind: {kind}. Must be 'checking' or 'savings'",
            None,
            "kind",
            kind,
        )


def validate_rate(rate, account_id=None):
    """Validate interest rate."""
    if not isinstance(rate, (int, float)):
        raise InvalidAccountError(
            f"Rate must be a number", account_id, "rate", rate
        )
    if rate < 0 or rate > 1:
        raise InvalidAccountError(
            f"Rate must be between 0 and 1", account_id, "rate", rate
        )
    if rate == 0:
        raise InvalidAccountError(
            f"Rate cannot be zero for accrue_interest", account_id, "rate", rate
        )


def validate_same_account(from_id, to_id):
    """Validate that two account IDs are different."""
    if from_id == to_id:
        raise InvalidAccountError(
            f"Source and destination accounts must be different", from_id, "account_id", from_id
        )