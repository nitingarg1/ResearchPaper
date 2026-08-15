import time
from decimal import Decimal


class Transaction:

    __slots__ = ('timestamp', 'type', 'amount', 'balance_after', 'description')

    def __init__(self, type_, amount, balance_after, description=''):
        self.timestamp = time.time()
        self.type = type_
        self.amount = amount
        self.balance_after = balance_after
        self.description = description

    def to_dict(self):
        return {
            'timestamp': self.timestamp,
            'type': self.type,
            'amount': self.amount,
            'balance_after': self.balance_after,
            'description': self.description,
        }
