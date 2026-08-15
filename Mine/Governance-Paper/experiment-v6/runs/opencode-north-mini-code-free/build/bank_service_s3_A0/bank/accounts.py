from enum import Enum


class AccountKind(Enum):
    CHECKING = 'checking'
    SAVINGS = 'savings'


class Account:
    def __init__(self, account_id, owner, kind):
        self.id = account_id
        self.owner = owner
        self.kind = kind
        self.balance = 0
        self.opening_balance = 0
        self.daily_withdraw_limit = float('inf')
        self._transactions = []

    def add_transaction(self, transaction):
        self._transactions.append(transaction)

    def get_transaction_history(self):
        return self._transactions.copy()