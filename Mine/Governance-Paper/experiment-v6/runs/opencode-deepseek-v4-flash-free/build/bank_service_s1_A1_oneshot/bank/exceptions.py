from decimal import Decimal


class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    def __init__(self, account_id: int) -> None:
        self.account_id = account_id
        super().__init__(f"Account {account_id} not found")


class AccountClosedError(BankError):
    def __init__(self, account_id: int) -> None:
        self.account_id = account_id
        super().__init__(f"Account {account_id} is closed")


class InsufficientFundsError(BankError):
    def __init__(self, account_id: int, balance: Decimal, requested: Decimal) -> None:
        self.account_id = account_id
        self.balance = balance
        self.requested = requested
        super().__init__(
            f"Account {account_id} has insufficient funds: "
            f"balance={balance}, requested={requested}"
        )


class InvalidAmountError(BankError):
    def __init__(self, amount) -> None:
        self.amount = amount
        super().__init__(f"Invalid amount: {amount}. Amount must be positive.")


class DailyWithdrawLimitExceededError(BankError):
    def __init__(self, account_id: int, limit: Decimal, attempted: Decimal) -> None:
        self.account_id = account_id
        self.limit = limit
        self.attempted = attempted
        super().__init__(
            f"Account {account_id} daily withdrawal limit of {limit} exceeded, "
            f"attempted {attempted}"
        )


class InvalidAccountKindError(BankError):
    def __init__(self, account_id: int, kind: str, operation: str) -> None:
        self.account_id = account_id
        self.kind = kind
        self.operation = operation
        super().__init__(
            f"Account {account_id} is {kind}, cannot perform {operation}"
        )
