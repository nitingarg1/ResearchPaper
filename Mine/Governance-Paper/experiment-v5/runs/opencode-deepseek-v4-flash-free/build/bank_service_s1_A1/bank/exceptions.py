class BankError(Exception):
    """Base exception for all bank errors."""
    pass


class AccountNotFoundError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(f"Account {account_id} not found")


class AccountClosedError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(f"Account {account_id} is closed")


class InvalidAmountError(BankError):
    pass


class InsufficientFundsError(BankError):
    def __init__(self, account_id, balance, amount):
        self.account_id = account_id
        self.balance = balance
        self.amount = amount
        super().__init__(
            f"Account {account_id} has insufficient funds. "
            f"Balance: {balance}, requested: {amount}"
        )


class DailyWithdrawLimitExceededError(BankError):
    def __init__(self, account_id, limit, attempted):
        self.account_id = account_id
        self.limit = limit
        self.attempted = attempted
        super().__init__(
            f"Account {account_id} daily withdrawal limit {limit} "
            f"exceeded, attempted {attempted}"
        )


class InvalidAccountKindError(BankError):
    def __init__(self, kind):
        self.kind = kind
        super().__init__(
            f"Invalid account kind: {kind!r}. Must be 'checking' or 'savings'"
        )


class SavingsOnlyError(BankError):
    def __init__(self, operation):
        super().__init__(f"{operation} is only allowed on savings accounts")


class SameAccountTransferError(BankError):
    def __init__(self):
        super().__init__("Cannot transfer between the same account")


class BalanceNotZeroError(BankError):
    def __init__(self, account_id, balance):
        self.account_id = account_id
        self.balance = balance
        super().__init__(
            f"Cannot close account {account_id} with non-zero balance: {balance}"
        )
