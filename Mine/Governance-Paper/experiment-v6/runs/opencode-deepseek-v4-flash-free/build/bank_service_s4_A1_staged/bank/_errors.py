from __future__ import annotations


class BankError(Exception):
    def __init__(self, message: str, details: dict | None = None) -> None:
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class AccountNotFoundError(BankError):
    pass


class AccountClosedError(BankError):
    pass


class AccountBalanceNotZeroError(BankError):
    pass


class InsufficientFundsError(BankError):
    pass


class DailyLimitExceededError(BankError):
    pass


class LimitExceededError(BankError):
    pass


class ValidationError(BankError):
    pass
