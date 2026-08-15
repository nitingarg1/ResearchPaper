import enum
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


class AccountKind(enum.Enum):
    CHECKING = "checking"
    SAVINGS = "savings"


class TransactionType(enum.Enum):
    OPENING = "opening"
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    INTEREST = "interest"
    CLOSING = "closing"


@dataclass
class Account:
    account_id: str
    owner: str
    kind: AccountKind
    balance: Decimal
    daily_withdraw_limit: Optional[Decimal]
    is_closed: bool
    created_at: datetime
    closed_at: Optional[datetime]


@dataclass
class Transaction:
    transaction_id: str
    account_id: str
    type: TransactionType
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    timestamp: datetime
    related_account_id: Optional[str]
    idempotency_key: Optional[str]
    description: Optional[str]


@dataclass
class IdempotencyRecord:
    idempotency_key: str
    from_id: str
    to_id: str
    amount: Decimal
    timestamp: datetime
