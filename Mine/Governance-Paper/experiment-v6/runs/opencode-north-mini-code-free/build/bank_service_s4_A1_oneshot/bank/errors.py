from decimal import Decimal

class InsufficientFundsError(Exception):
    pass

class PermissionError(Exception):
    pass

class BalanceError(Exception):
    pass
