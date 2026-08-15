class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(f"Account '{account_id}' not found")


class InsufficientFundsError(BankError):
    def __init__(self, account_id, balance, amount):
        self.account_id = account_id
        self.balance = balance
        self.amount = amount
        super().__init__(
            f"Account '{account_id}' has insufficient funds: "
            f"balance={balance}, attempted={amount}"
        )


class InvalidAmountError(BankError):
    def __init__(self, amount):
        self.amount = amount
        super().__init__(f"Invalid amount: {amount}. Must be positive.")


class AccountClosedError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(f"Account '{account_id}' is closed")


class DailyLimitExceededError(BankError):
    def __init__(self, account_id, limit, attempted_today):
        self.account_id = account_id
        self.limit = limit
        self.attempted_today = attempted_today
        super().__init__(
            f"Account '{account_id}' daily withdraw limit {limit} exceeded: "
            f"{attempted_today} attempted today"
        )


class WrongAccountTypeError(BankError):
    def __init__(self, account_id, expected_kind, actual_kind):
        self.account_id = account_id
        self.expected_kind = expected_kind
        self.actual_kind = actual_kind
        super().__init__(
            f"Account '{account_id}' is '{actual_kind}', not '{expected_kind}'"
        )


class SameAccountTransferError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(f"Cannot transfer from an account to itself: '{account_id}'")


class DuplicateIdempotencyError(BankError):
    def __init__(self, key):
        self.key = key
        super().__init__(
            f"Idempotency key '{key}' already used with different transfer parameters"
        )


class NonZeroBalanceError(BankError):
    def __init__(self, account_id, balance):
        self.account_id = account_id
        self.balance = balance
        super().__init__(
            f"Account '{account_id}' has non-zero balance {balance}; "
            "must be zero to close"
        )
