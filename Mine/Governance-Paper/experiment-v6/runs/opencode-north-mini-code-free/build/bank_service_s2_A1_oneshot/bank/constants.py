"""
Constants and configuration for the bank package.

Contains default values, limits, and configuration parameters.
"""

from enum import Enum, unique


@unique
class AccountKind(str, Enum):
    CHECKING = "checking"
    SAVINGS = "savings"


@unique
class TransactionType(str, Enum):
    DEPOSIT = "deposit"
    WITHDRAW = "withdraw"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    INTEREST = "interest"
    CLOSE = "close"


DEFAULT_DAILY_LIMITS = {
    AccountKind.CHECKING: 10000.0,
    AccountKind.SAVINGS: 5000.0,
}

ACCOUNT_ID_PREFIX = "ACC"
TRANSACTION_ID_PREFIX = "TXN"

MIN_BALANCE_PRECISION = 0.01
MIN_RATE_PRECISION = 0.0001