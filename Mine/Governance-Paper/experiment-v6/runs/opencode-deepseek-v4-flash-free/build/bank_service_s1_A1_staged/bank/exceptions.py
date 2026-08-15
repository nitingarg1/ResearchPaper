class BankError(Exception):
    pass


class OwnerRequiredError(BankError):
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


class InvalidAccountKindError(BankError):
    pass


class SameAccountTransferError(BankError):
    pass


class DuplicateIdempotencyError(BankError):
    pass


class CannotCloseWithBalanceError(BankError):
    pass
