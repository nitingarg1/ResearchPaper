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


class DailyWithdrawLimitExceededError(BankError):
    pass


class SavingsOnlyError(BankError):
    pass


class TransferToSameAccountError(BankError):
    pass


class DuplicateIdempotencyKeyError(BankError):
    pass


class NonZeroBalanceError(BankError):
    pass
