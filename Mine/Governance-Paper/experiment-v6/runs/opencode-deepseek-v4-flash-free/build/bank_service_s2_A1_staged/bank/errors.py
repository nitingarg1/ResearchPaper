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


class UnsupportedOperationError(BankError):
    pass


class DailyLimitExceededError(BankError):
    pass


class TransferToSelfError(BankError):
    pass


class DuplicateIdempotencyError(BankError):
    pass


class NegativeBalanceError(BankError):
    pass


class AccountNotEmptyError(BankError):
    pass


class InvalidOwnerError(BankError):
    pass


class InvalidAccountKindError(BankError):
    pass
