class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    pass


class AccountClosedError(BankError):
    pass


class InsufficientFundsError(BankError):
    pass


class InvalidAmountError(BankError):
    pass


class DailyWithdrawLimitExceededError(BankError):
    pass


class OperationNotAllowedError(BankError):
    pass


class IdempotencyKeyAlreadyUsedError(BankError):
    pass
