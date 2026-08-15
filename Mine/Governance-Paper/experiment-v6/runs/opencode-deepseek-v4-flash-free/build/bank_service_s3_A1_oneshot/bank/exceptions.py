class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    def __init__(self, account_id):
        super().__init__(f"Account not found: {account_id}")


class AccountClosedError(BankError):
    def __init__(self, account_id):
        super().__init__(f"Account is closed: {account_id}")


class InsufficientFundsError(BankError):
    def __init__(self, account_id, balance, requested):
        super().__init__(
            f"Insufficient funds in {account_id}: "
            f"balance={balance}, requested={requested}"
        )


class DailyLimitExceededError(BankError):
    def __init__(self, account_id, limit, attempted):
        super().__init__(
            f"Daily withdrawal limit exceeded for {account_id}: "
            f"limit={limit}, attempted={attempted}"
        )


class OperationNotAllowedError(BankError):
    def __init__(self, message):
        super().__init__(message)


class BalanceNotZeroError(BankError):
    def __init__(self, account_id, balance):
        super().__init__(
            f"Cannot close account {account_id}: balance is {balance}, "
            f"must be 0"
        )


class IdempotencyConflictError(BankError):
    def __init__(self, key, existing, new):
        super().__init__(
            f"Idempotency key '{key}' was already used for a different "
            f"transfer: existing={existing}, new={new}"
        )
