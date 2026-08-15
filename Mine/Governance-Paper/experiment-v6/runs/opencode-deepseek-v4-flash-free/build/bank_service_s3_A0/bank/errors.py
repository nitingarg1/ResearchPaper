class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(f"Account {account_id} not found")


class InsufficientFundsError(BankError):
    def __init__(self, account_id, balance, requested):
        self.account_id = account_id
        self.balance = balance
        self.requested = requested
        super().__init__(
            f"Account {account_id} has insufficient funds: "
            f"balance={balance}, requested={requested}"
        )


class InvalidAmountError(BankError):
    def __init__(self, amount):
        self.amount = amount
        super().__init__(f"Invalid amount: {amount}")


class AccountClosedError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(f"Account {account_id} is closed")


class DailyLimitExceededError(BankError):
    def __init__(self, account_id, limit, attempted):
        self.account_id = account_id
        self.limit = limit
        self.attempted = attempted
        super().__init__(
            f"Daily withdrawal limit exceeded for account {account_id}: "
            f"limit={limit}, attempted total={attempted}"
        )


class SavingsOnlyError(BankError):
    def __init__(self, account_id):
        self.account_id = account_id
        super().__init__(
            f"Account {account_id} is not a savings account; "
            f"interest accrual is only for savings accounts"
        )


class NonZeroBalanceError(BankError):
    def __init__(self, account_id, balance):
        self.account_id = account_id
        self.balance = balance
        super().__init__(
            f"Cannot close account {account_id}: "
            f"balance is {balance}, must be 0"
        )


class IdempotencyConflictError(BankError):
    def __init__(self, key, existing_from, existing_to, existing_amount):
        self.key = key
        super().__init__(
            f"Idempotency key {key!r} already used for "
            f"transfer({existing_from}, {existing_to}, {existing_amount})"
        )
