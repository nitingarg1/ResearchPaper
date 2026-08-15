class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    pass


class AccountNotActiveError(BankError):
    pass


class InvalidAmountError(BankError):
    pass


class InsufficientFundsError(BankError):
    pass


class DailyLimitExceededError(BankError):
    pass


class InvalidAccountKindError(BankError):
    pass


class SavingsOnlyError(BankError):
    pass


class BalanceNotZeroError(BankError):
    pass
