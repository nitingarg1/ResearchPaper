from typing import Union

class BankError(Exception):
    pass

class InsufficientFundsError(BankError):
    pass

class InvalidAccountError(BankError):
    pass

class InvalidTransactionError(BankError):
    pass

class ValidationError(BankError):
    pass