from datetime import datetime
from enum import Enum


class TransactionType(Enum):
    DEPOSIT = 'deposit'
    WITHDRAWAL = 'withdrawal'
    TRANSFER_OUT = 'transfer_out'
    TRANSFER_IN = 'transfer_in'
    INTEREST = 'interest'


class Transaction:
    def __init__(self, type_, amount, account_id, to_account_id=None):
        self.type = type_
        self.amount = amount
        self.account_id = account_id
        self.to_account_id = to_account_id
        self.timestamp = datetime.now()
        self.id = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{account_id}"

    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type.value,
            'amount': self.amount,
            'account_id': self.account_id,
            'to_account_id': self.to_account_id,
            'timestamp': self.timestamp.isoformat()
        }