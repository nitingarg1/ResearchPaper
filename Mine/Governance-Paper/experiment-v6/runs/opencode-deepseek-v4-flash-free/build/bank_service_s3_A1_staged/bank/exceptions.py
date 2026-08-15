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


class InvalidAccountKindError(BankError):
    pass


class DailyWithdrawLimitExceededError(BankError):
    pass


class SameAccountTransferError(BankError):
    pass


class DuplicateTransferError(BankError):
    pass


class InvalidOwnerError(BankError):
    pass
