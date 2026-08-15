class BankError(Exception):
    """Base exception for all bank-domain errors."""


class AccountNotFoundError(BankError):
    """Raised when an operation references a non-existent account."""


class AccountClosedError(BankError):
    """Raised when an operation targets a closed account."""


class InvalidAmountError(BankError):
    """Raised when an amount is zero or negative."""


class InsufficientFundsError(BankError):
    """Raised when a withdrawal or transfer exceeds the available balance."""


class InvalidKindError(BankError):
    """Raised when an account kind is not 'checking' or 'savings'."""


class DailyWithdrawLimitExceededError(BankError):
    """Raised when a withdrawal would exceed the daily withdraw limit."""


class SavingsOnlyError(BankError):
    """Raised when a savings-only operation targets a non-savings account."""


class InvalidRateError(BankError):
    """Raised when an interest rate is outside [0, 1]."""


class NonZeroBalanceError(BankError):
    """Raised when attempting to close an account with a non-zero balance."""


class SameAccountTransferError(BankError):
    """Raised when a transfer's source and destination are the same account."""


class IdempotencyKeyConflictError(BankError):
    """Raised when an idempotency key is reused with different parameters."""
