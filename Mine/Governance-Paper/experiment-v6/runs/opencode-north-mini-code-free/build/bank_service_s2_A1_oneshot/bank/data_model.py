"""
Data models for the bank package.

Contains core data structures: Account, Transaction, and related enums.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, unique
from typing import List, Dict, Optional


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


@dataclass
class Transaction:
    id: str
    account_id: str
    type: TransactionType
    amount: float
    timestamp: datetime
    description: str
    reference_id: Optional[str] = None

    def to_dict(self):
        return {
            "id": self.id,
            "account_id": self.account_id,
            "type": self.type.value,
            "amount": self.amount,
            "timestamp": self.timestamp.isoformat(),
            "description": self.description,
            "reference_id": self.reference_id,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"],
            account_id=data["account_id"],
            type=TransactionType(data["type"]),
            amount=data["amount"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            description=data["description"],
            reference_id=data.get("reference_id"),
        )

    @property
    def is_debit(self):
        return self.type in {TransactionType.WITHDRAW, TransactionType.TRANSFER_OUT, TransactionType.INTEREST}

    @property
    def is_credit(self):
        return self.type in {TransactionType.DEPOSIT, TransactionType.TRANSFER_IN}


@dataclass
class Account:
    id: str
    owner: str
    kind: AccountKind
    balance: float = 0.0
    daily_withdrawn_today: float = 0.0
    is_closed: bool = False
    transaction_history: List[Transaction] = field(default_factory=list)

    @property
    def can_withdraw(self, amount):
        if self.is_closed:
            return False
        return self.balance >= amount and self.daily_withdrawn_today + amount <= self.daily_limit

    @property
    def can_close(self):
        return not self.is_closed and abs(self.balance) < 0.01

    def record_daily_withdrawal(self, amount):
        self.daily_withdrawn_today += amount

    def reset_daily_withdrawals(self):
        self.daily_withdrawn_today = 0.0

    def add_to_balance(self, amount):
        self.balance += amount

    def subtract_from_balance(self, amount):
        self.balance -= amount

    def add_transaction(self, transaction):
        self.transaction_history.insert(0, transaction)

    def close(self):
        self.is_closed = True