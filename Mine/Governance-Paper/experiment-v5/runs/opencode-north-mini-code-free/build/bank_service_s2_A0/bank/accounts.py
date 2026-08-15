import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Union
from enum import Enum

from .transactions import Transaction, TRANSACTION_TYPES


class Account:
    def __init__(self, owner: str, kind: str = 'checking'):
        if kind not in ['checking', 'savings']:
            raise ValueError("kind must be 'checking' or 'savings'")
        self.id = str(uuid.uuid4())
        self.owner = owner
        self.kind = kind
        self.balance = 0.0
        self.transactions: List[Transaction] = []
        self.daily_withdraw_limit = 1000.0
        self.daily_withdrawals: Dict[str, float] = {}

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'owner': self.owner,
            'kind': self.kind,
            'balance': self.balance,
            'daily_withdraw_limit': self.daily_withdraw_limit,
            'daily_withdrawals': self.daily_withdrawals,
        }