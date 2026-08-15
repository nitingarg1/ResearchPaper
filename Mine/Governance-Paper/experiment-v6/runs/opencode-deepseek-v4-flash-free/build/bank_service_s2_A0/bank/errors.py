class BankError(Exception):
    """Base exception for all bank operations."""


class AccountNotFound(BankError):
    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f"Account {account_id!r} not found")


class InsufficientFunds(BankError):
    def __init__(self, account_id: str, balance: int, requested: int) -> None:
        self.account_id = account_id
        self.balance = balance
        self.requested = requested
        super().__init__(
            f"Account {account_id!r} has insufficient funds. "
            f"Balance: {balance}, Requested: {requested}"
        )


class InvalidOperation(BankError):
    """Raised when an operation is not allowed."""


class DailyLimitExceeded(BankError):
    def __init__(self, account_id: str, limit: int, attempted: int) -> None:
        self.account_id = account_id
        self.limit = limit
        self.attempted = attempted
        super().__init__(
            f"Daily withdrawal limit exceeded for account {account_id!r}. "
            f"Limit: {limit}, Attempted: {attempted}"
        )


class DuplicateTransaction(BankError):
    """Raised when an idempotency key has already been used."""
