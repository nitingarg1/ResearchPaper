from datetime import datetime
from decimal import Decimal
from .errors import InsufficientFundsError, PermissionError, BalanceError

class Accounts:
    def __init__(self):
        self._accounts = []
        self._id_counter = 1

    def create(self, owner, kind):
        account_id = self._id_counter
        self._id_counter += 1

        account = {
            'id': account_id,
            'owner': owner,
            'type': kind,
            'balance': Decimal('0'),
            'daily_withdraw_limit': Decimal('100000'),
            'daily_withdraw_used': Decimal('0'),
            'created_at': datetime.now()
        }

        self._accounts.append(account)
        return account_id

    def ensure_exists(self, account_id):
        for account in self._accounts:
            if account['id'] == account_id:
                return
        raise KeyError(f"Account {account_id} not found")

    def get(self, account_id):
        for account in self._accounts:
            if account['id'] == account_id:
                return account
        raise KeyError(f"Account {account_id} not found")

    def get_balance(self, account_id):
        return self.get(account_id)['balance']

    def deposit(self, account_id, amount):
        account = self.get(account_id)
        account['balance'] += Decimal(str(amount))
        return account['balance']

    def withdraw(self, account_id, amount):
        account = self.get(account_id)
        account['balance'] -= Decimal(str(amount))
        account['daily_withdraw_used'] += Decimal(str(amount))
        return account['balance']

    def transfer_out(self, account_id, amount):
        return self.withdraw(account_id, amount)

    def transfer_in(self, account_id, amount):
        return self.deposit(account_id, amount)

    def ensure_sufficient_balance(self, account_id, amount):
        balance = self.get_balance(account_id)
        if balance < Decimal(str(amount)):
            raise InsufficientFundsError(f"Account {account_id} has insufficient balance")

    def accrue_interest(self, account_id, interest_amount):
        account = self.get(account_id)
        account['balance'] += Decimal(str(interest_amount))
        return account['balance']

    def set_daily_limit(self, account_id, limit):
        account = self.get(account_id)
        account['daily_withdraw_limit'] = Decimal(str(limit))

    def reset_daily_usage(self, account_id):
        account = self.get(account_id)
        account['daily_withdraw_used'] = Decimal('0')

    def delete(self, account_id):
        for account in self._accounts:
            if account['id'] == account_id:
                balance = account['balance']
                self._accounts = [a for a in self._accounts if a['id'] != account_id]
                return balance
        raise KeyError(f"Account {account_id} not found")

    def get_total_balance(self):
        return sum(a['balance'] for a in self._accounts)

    @property
    def accounts(self):
        return self._accounts
