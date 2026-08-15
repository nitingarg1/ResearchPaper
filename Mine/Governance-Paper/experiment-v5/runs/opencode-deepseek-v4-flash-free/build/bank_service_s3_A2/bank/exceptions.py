from decimal import Decimal


class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    pass


class AccountClosedError(BankError):
    pass


class InsufficientFundsError(BankError):
    def __init__(self, balance, requested):
        self.balance = balance
        self.requested = requested
        super().__init__(
            f"Insufficient funds: balance {balance}, requested {requested}"
        )


class InvalidAmountError(BankError):
    pass


class DailyLimitExceededError(BankError):
    def __init__(self, limit, attempted):
        self.limit = limit
        self.attempted = attempted
        super().__init__(
            f"Daily withdrawal limit of {limit} exceeded by {attempted - limit}"
        )


class OperationNotAllowedError(BankError):
    pass
