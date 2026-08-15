class BankError(Exception):
    """Base exception for all bank errors."""


class AccountNotFoundError(BankError):
    """Raised when an account ID doesn't exist."""


class AccountAlreadyClosedError(BankError):
    """Raised when attempting an operation on a closed account."""


class InvalidAccountTypeError(BankError):
    """Raised when checking/savings constraint is violated."""


class InsufficientFundsError(BankError):
    """Raised when account balance is less than required amount."""


class DailyLimitExceededError(BankError):
    """Raised when daily withdrawal limit is exceeded."""


class InvalidTransactionError(BankError):
    """Raised for amount or transfer validation failures."""


class InvalidInputError(BankError):
    """Raised for invalid parameters provided."""


class SystemConstraintError(BankError):
    """Raised for system-wide limits or constraints."""