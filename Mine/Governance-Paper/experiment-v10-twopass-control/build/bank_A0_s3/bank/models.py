from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict
from datetime import datetime
import time

class AccountType(Enum):
    CHECKING = 'checking'
    SAVINGS = 'savings'

    def __str__(self):
        return self.value

@dataclass
class Transaction:
    amount: float
    timestamp: datetime
    transaction_type: str

@dataclass
class TransactionRecord(Transaction):
    transaction_id: str

    def to_dict(self) -> Dict:
        return {
            'transaction_id': self.transaction_id,
            'amount': self.amount,
            'timestamp': self.timestamp.isoformat(),
            'transaction_type': self.transaction_type
        }

@dataclass
class Account:
    account_type: AccountType
    account_owner: str
    balance: float = 0.0
    withdraw_limit: float = float('inf')
    opening_balance: float = field(default_factory=lambda: 0.0)
    _transaction_history: List[TransactionRecord] = field(default_factory=list)

    @property
    def account_id(self) -> str:
        return f"{self.account_owner}_{self.account_type.value}_{int(time.time() * 1000)}"

    def deposit(self, amount: float) -> None:
        self.balance += amount
        if self.opening_balance == 0.0:
            self.opening_balance = self.balance
        transaction = TransactionRecord(
            transaction_id=f"dep_{self.account_id}_{len(self._transaction_history)}",
            amount=amount,
            timestamp=datetime.now(),
            transaction_type='deposit'
        )
        self._transaction_history.append(transaction)

    def withdraw(self, amount: float) -> None:
        if self.balance < amount:
            raise Exception(f"Insufficient funds: {self.balance}")
        self.balance -= amount
        transaction = TransactionRecord(
            transaction_id=f"wit_{self.account_id}_{len(self._transaction_history)}",
            amount=-amount,
            timestamp=datetime.now(),
            transaction_type='withdraw'
        )
        self._transaction_history.append(transaction)

    def get_history(self) -> List[TransactionRecord]:
        return self._transaction_history.copy()