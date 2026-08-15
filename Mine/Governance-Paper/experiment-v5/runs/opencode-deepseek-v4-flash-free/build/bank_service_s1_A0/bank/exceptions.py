from decimal import Decimal


class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    def __init__(self, account_id: str):
        self.account_id = account_id
        super().__init__(f"Account {account_id!r} not found")


class AccountClosedError(BankError):
    def __init__(self, account_id: str):
        self.account_id = account_id
        super().__init__(f"Account {account_id!r} is closed")


class InsufficientFundsError(BankError):
    def __init__(self, account_id: str, balance: Decimal, requested: Decimal):
        self.account_id = account_id
        self.balance = balance
        self.requested = requested
        super().__init__(
            f"Account {account_id!r} has insufficient funds. "
            f"Balance: {balance}, Requested: {requested}"
        )


class InvalidAmountError(BankError):
    def __init__(self, amount: object):
        self.amount = amount
        super().__init__(f"Invalid amount: {amount!r}. Amount must be positive.")


class DailyWithdrawLimitExceededError(BankError):
    def __init__(self, account_id: str, limit: Decimal, attempted: Decimal):
        self.account_id = account_id
        self.limit = limit
        self.attempted = attempted
        super().__init__(
            f"Account {account_id!r} daily withdraw limit of {limit} exceeded. "
            f"Daily total would be {attempted}."
        )


class InvalidAccountKindError(BankError):
    def __init__(self, kind: str):
        self.kind = kind
        super().__init__(f"Invalid account kind: {kind!r}. Must be 'checking' or 'savings'.")


class InterestNotAllowedError(BankError):
    def __init__(self, account_id: str, kind: str):
        self.account_id = account_id
        self.kind = kind
        super().__init__(
            f"Interest can only be accrued on savings accounts. "
            f"Account {account_id!r} is '{kind}'."
        )


class AccountNotEmptyError(BankError):
    def __init__(self, account_id: str, balance: Decimal):
        self.account_id = account_id
        self.balance = balance
        super().__init__(
            f"Cannot close account {account_id!r} with non-zero balance: {balance}"
        )


class IdempotencyConflictError(BankError):
    def __init__(self, key: str):
        self.key = key
        super().__init__(f"Idempotency key {key!r} already used with different parameters")
