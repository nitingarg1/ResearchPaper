"""
Custom exceptions for the banking system.
"""

from typing import Any


class BankingError(Exception):
    """Base exception for all banking errors."""

    def __init__(self, message: str, details: Any = None):
        super().__init__(message)
        self.message = message
        self.details = details

    def __str__(self) -> str:
        return f"{self.__class__.__name__}: {self.message}"


class AccountAlreadyClosedError(BankingError):
    """Raised when attempting operations on a closed account."""

    def __init__(self, account_id: int):
        super__init__(f"Account {account_id} is already closed")
        self.account_id = account_id


class DuplicateIdempotencyKeyError(BankingError):
    """Raised when reusing an idempotency key."""

    def __init__(self, idempotency_key: str):
        super().__init__(f"Idempotency key '{idempotency_key}' has already been used")
        self.idempotency_key = idempotency_key


class DailyWithdrawLimitExceededError(BankingError):
    """Raised when daily withdrawal limit is exceeded."""

    def __init__(self, account_id: int, limit: float, total_today: float):
        super().__init__(
            f"Daily withdrawal limit exceeded for account {account_id}. "
            f"Limit: {limit}, Total today: {total_today}"
        )
        self.account_id = account_id
        self.limit = limit
        self.total_today = total_today


class InvalidAccountTypeError(BankingError):
    """Raised when performing operations not allowed for account type."""

    def __init__(self, account_id: int, operation: str, account_type: str):
        super().__init__(
            f"Invalid account type '{account_type}' for operation '{operation}' "
            f"on account {account_id}"
        )
        self.account_id = account_id
        self.operation = operation
        self.account_type = account_type


class InvalidInputError(BankingError):
    """Raised for invalid input parameters."""


class NegativeAmountError(InvalidInputError):
    """Raised when attempting negative amounts."""

    def __init__(self, amount: float):
        super().__init__(f"Amount cannot be negative: {amount}")
        self.amount = amount


class ZeroBalanceError(BankingError):
    """Raised when attempting operations requiring zero balance when balance is not zero."""

    def __init__(self, account_id: int, balance: float, required_zero: bool = False):
        if required_zero:
            message = f"Account {account_id} must have exactly zero balance to be closed, but has {balance}"
        else:
            message = f"Account {account_id} must have zero balance, but has {balance}"
        super().__init__(message)
        self.account_id = account_id
        self.balance = balance
        self.required_zero = required_zero