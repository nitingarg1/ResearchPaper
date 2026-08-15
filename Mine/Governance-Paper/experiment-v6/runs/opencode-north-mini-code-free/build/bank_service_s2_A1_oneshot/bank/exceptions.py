"""
Custom exceptions for the bank package.

Defines a hierarchy of banking-specific exceptions for proper error handling.
"""
class BankingError(Exception):
    """Base exception for all banking errors."""

    def __init__(self, message, account_id=None, **kwargs):
        super().__init__(message)
        self.message = message
        self.account_id = account_id
        for key, value in kwargs.items():
            setattr(self, key, value)

    def __str__(self):
        if self.account_id:
            return f"{self.message} (Account: {self.account_id})"
        return self.message


class AccountNotFoundError(BankingError):
    """Raised when an account is not found."""

    def __init__(self, message, account_id):
        super().__init__(message, account_id=account_id)


class InsufficientFundsError(BankingError):
    """Raised when attempting to withdraw more than available balance."""

    def __init__(self, message, account_id, balance, amount):
        super().__init__(message, account_id=account_id)
        self.balance = balance
        self.amount = amount


class InvalidAmountError(BankingError):
    """Raised when an amount is invalid (negative, zero, etc.)."""

    def __init__(self, message, account_id, amount):
        super().__init__(message, account_id=account_id)
        self.amount = amount


class AccountClosedError(BankingError):
    """Raised when attempting operations on a closed account."""

    def __init__(self, message, account_id):
        super().__init__(message, account_id=account_id)


class LimitExceededError(BankingError):
    """Raised when a withdrawal limit is exceeded."""

    def __init__(self, message, account_id, current_daily, amount, limit):
        super().__init__(message, account_id=account_id)
        self.current_daily = current_daily
        self.amount = amount
        self.limit = limit


class DuplicateIdempotencyError(BankingError):
    """Raised when an idempotency_key is reused."""

    def __init__(self, message, idempotency_key, transaction_id):
        super().__init__(message, reference_id=idempotency_key)
        self.idempotency_key = idempotency_key
        self.transaction_id = transaction_id


class InvalidAccountError(BankingError):
    """Raised when account doesn't meet requirements."""

    def __init__(self, message, account_id, field, value):
        super().__init__(message, account_id=account_id)
        self.field = field
        self.value = value