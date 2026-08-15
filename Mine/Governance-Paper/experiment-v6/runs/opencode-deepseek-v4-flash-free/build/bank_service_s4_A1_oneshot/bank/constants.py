from decimal import Decimal
from enum import Enum


class AccountType(str, Enum):
    CHECKING = "checking"
    SAVINGS = "savings"


class TransactionType(str, Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    INTEREST = "interest"
    FEE = "fee"
    CLOSURE_PAYOUT = "closure_payout"


DEFAULT_DAILY_WITHDRAW_LIMIT = Decimal("1000.00")
MAX_DECIMAL_PLACES = 2
