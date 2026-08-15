from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional


class TransactionType(Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    INTEREST = "interest"


@dataclass
class Transaction:
    txn_id: int
    account_id: int
    type: TransactionType
    amount: Decimal
    timestamp: datetime
    balance_before: Decimal
    balance_after: Decimal
    description: str = ""
    idempotency_key: Optional[str] = None
    transfer_pair_id: Optional[int] = None
