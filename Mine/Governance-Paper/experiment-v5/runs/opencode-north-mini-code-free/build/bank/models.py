from enum import Enum
from typing import List, Dict, Any, Literal, Optional
from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime

AccountKind = Literal['checking', 'savings']


@dataclass(frozen=True)
class Account:
    id: str
    owner: str
    kind: AccountKind = 'checking'
    balance: Decimal = Decimal('0')


@dataclass(frozen=True)
class Transaction:
    id: str
    account_id: str
    amount: Decimal
    balance_before: Decimal
    balance_after: Decimal
    timestamp: datetime
    transaction_type: str
    metadata: Dict[str, Any] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'account_id': self.account_id,
            'amount': float(self.amount),
            'balance_before': float(self.balance_before),
            'balance_after': float(self.balance_after),
            'timestamp': self.timestamp.isoformat(),
            'type': self.transaction_type,
            'metadata': self.metadata or {}
        }
