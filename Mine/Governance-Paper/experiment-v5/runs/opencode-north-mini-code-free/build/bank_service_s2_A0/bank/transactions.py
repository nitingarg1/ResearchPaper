"""
Transaction and transaction type definitions for the banking system.
Handles transaction creation, recording, and audit trail management.
"""

import uuid
from typing import Dict, List
from enum import Enum


class TransactionType(Enum):
    DEPOSIT = 1
    WITHDRAW = 2
    TRANSFER = 3
    ACCOUNT_OPEN = 4
    ACCOUNT_CLOSE = 5
    INTEREST = 6


TRANSACTION_TYPES = {
    'deposit': TransactionType.DEPOSIT,
    'withdraw': TransactionType.WITHDRAW,
    'transfer': TransactionType.TRANSFER,
    'account_open': TransactionType.ACCOUNT_OPEN,
    'account_close': TransactionType.ACCOUNT_CLOSE,
    'interest': TransactionType.INTEREST,
}


class Transaction:
    def __init__(
        self,
        transaction_id: str,
        transaction_type: int,
        account_id: str,
        amount: float,
        details: dict,
        balance_after: float,
        timestamp: str = None
    ):
        self.id = transaction_id
        self.type = transaction_type
        self.account_id = account_id
        self.amount = amount
        self.details = details
        self.balance_after = balance_after
        self.timestamp = timestamp or self._generate_timestamp()

    def _generate_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'type': self.type,
            'account_id': self.account_id,
            'amount': self.amount,
            'details': self.details,
            'balance_after': self.balance_after,
            'timestamp': self.timestamp
        }

    @classmethod
    def create(
        cls,
        transaction_type: int,
        account_id: str,
        amount: float,
        details: dict,
        balance_after: float
    ) -> 'Transaction':
        transaction_id = f"{transaction_type}-{uuid.uuid4()}"
        return cls(
            transaction_id,
            transaction_type,
            account_id,
            amount,
            details,
            balance_after
        )