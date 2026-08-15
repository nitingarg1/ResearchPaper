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


class InvalidAccountKindError(BankError):
    pass


class DailyWithdrawLimitExceededError(BankError):
    pass


class TransferToSameAccountError(BankError):
    pass


class AccountNotSavingsError(BankError):
    pass


class AccountBalanceNotZeroError(BankError):
    pass


class IdempotencyKeyMismatchError(BankError):
    pass
