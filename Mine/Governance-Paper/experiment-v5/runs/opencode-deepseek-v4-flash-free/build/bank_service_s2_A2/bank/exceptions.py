class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    pass


class AccountClosedError(BankError):
    pass


class InvalidAmountError(BankError):
    pass


class InsufficientFundsError(BankError):
    pass


class DailyLimitExceededError(BankError):
    pass


class InvalidAccountTypeError(BankError):
    pass


class SameAccountTransferError(BankError):
    pass


class InvalidOperationError(BankError):
    pass
