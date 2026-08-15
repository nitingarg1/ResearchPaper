class BankError(Exception):
    """Base exception for all bank errors."""


class AccountNotFoundError(BankError):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"Account not found: {account_id}")


class InsufficientFundsError(BankError):
    def __init__(self, account_id: str, balance: float, requested: float) -> None:
        super().__init__(
            f"Account {account_id} has insufficient funds. "
            f"Balance: {balance}, Requested: {requested}"
        )


class InvalidAmountError(BankError):
    def __init__(self, amount: float) -> None:
        super().__init__(f"Invalid amount: {amount}. Amount must be positive.")


class DailyLimitExceededError(BankError):
    def __init__(self, account_id: str, limit: float, attempted: float) -> None:
        super().__init__(
            f"Account {account_id} daily withdrawal limit of {limit} exceeded. "
            f"Attempted: {attempted}"
        )


class InvalidAccountTypeError(BankError):
    def __init__(self, kind: str) -> None:
        super().__init__(f"Invalid account type: '{kind}'. Must be 'checking' or 'savings'.")


class SavingsOnlyOperationError(BankError):
    def __init__(self, operation: str) -> None:
        super().__init__(f"Operation '{operation}' is only allowed on savings accounts.")


class AccountNotClosedError(BankError):
    def __init__(self, account_id: str, balance: float) -> None:
        super().__init__(
            f"Account {account_id} has a non-zero balance ({balance}) "
            f"and cannot be closed."
        )


class DuplicateTransferError(BankError):
    def __init__(self, key: str) -> None:
        super().__init__(
            f"Transfer with idempotency key '{key}' has already been processed."
        )
