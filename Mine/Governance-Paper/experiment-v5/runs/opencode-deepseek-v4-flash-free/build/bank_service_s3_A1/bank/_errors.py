class BankError(Exception):
    """Base exception for all bank-related errors."""


class AccountNotFoundError(BankError):
    """Raised when an operation references a non-existent account."""


class AccountClosedError(BankError):
    """Raised when an operation targets a closed account."""


class InsufficientFundsError(BankError):
    """Raised when a withdrawal or transfer exceeds the available balance."""


class DailyLimitExceededError(BankError):
    """Raised when a withdrawal or transfer exceeds the daily withdrawal limit."""


class ValidationError(BankError):
    """Raised when input validation fails."""
