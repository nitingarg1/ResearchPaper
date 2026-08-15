class BankError(Exception):
    """Base exception for all bank operations."""


class AccountNotFoundError(BankError):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"Account not found: {account_id}")


class AccountClosedError(BankError):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"Account is closed: {account_id}")


class InsufficientFundsError(BankError):
    def __init__(self, account_id: str, balance: str, requested: str) -> None:
        super().__init__(f"Insufficient funds in {account_id}: balance={balance}, requested={requested}")


class DailyLimitExceededError(BankError):
    def __init__(self, account_id: str, limit: str, already_withdrawn: str, requested: str) -> None:
        super().__init__(
            f"Daily withdrawal limit exceeded for {account_id}: "
            f"limit={limit}, already_withdrawn={already_withdrawn}, requested={requested}"
        )


class ValidationError(BankError):
    def __init__(self, message: str) -> None:
        super().__init__(message)
