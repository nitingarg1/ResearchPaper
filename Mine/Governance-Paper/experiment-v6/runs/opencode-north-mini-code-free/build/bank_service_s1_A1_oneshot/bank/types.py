from decimal import Decimal
from datetime import datetime, date
from typing import Optional, Dict, List, Tuple, Union
from enum import Enum


class AccountType(str, Enum):
    CHECKING = 'checking'
    SAVINGS = 'savings'


class TransactionType(str, Enum):
    DEPOSIT = 'deposit'
    WITHDRAW = 'withdraw'
    TRANSFER = 'transfer'
    INTEREST = 'interest'


MoneyDecimal = Decimal
Amount = Union[Decimal, int, str]
