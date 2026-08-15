from datetime import datetime
import uuid
from .errors import InsufficientFundsError, PermissionError, BalanceError
from decimal import Decimal

class Transactions:
    def __init__(self):
        self._id_counter = 1
        self._idempotency_map = {}
        self._transactions = {}

    def generate_id(self):
        transaction_id = str(self._id_counter)
        self._id_counter += 1
        return transaction_id

    def add_creation_transaction(self, account_id, owner, kind):
        transaction_id = self.generate_id()
        timestamp = datetime.now()
        transaction = {
            'id': transaction_id,
            'timestamp': timestamp,
            'type': 'CREATION',
            'amount': 0,
            'balance_after': 0,
            'description': f'Account created for {owner}',
            'metadata': {'owner': owner, 'type': kind}
        }
        self._add_transaction(account_id, transaction)

    def add_deposit_transaction(self, account_id, amount, balance_after):
        transaction_id = self.generate_id()
        timestamp = datetime.now()
        transaction = {
            'id': transaction_id,
            'timestamp': timestamp,
            'type': 'DEPOSIT',
            'amount': amount,
            'balance_after': balance_after,
            'description': f'Deposited ${amount:.2f}',
            'metadata': {}
        }
        self._add_transaction(account_id, transaction)

    def add_withdrawal_transaction(self, account_id, amount, balance_after):
        transaction_id = self.generate_id()
        timestamp = datetime.now()
        transaction = {
            'id': transaction_id,
            'timestamp': timestamp,
            'type': 'WITHDRAW',
            'amount': amount,
            'balance_after': balance_after,
            'description': f'Withdrew ${amount:.2f}',
            'metadata': {}
        }
        self._add_transaction(account_id, transaction)

    def add_transfer_transaction(self, from_id, to_id, amount, from_balance_after, to_balance_after):
        transaction_id = self.generate_id()
        timestamp = datetime.now()

        from_transaction = {
            'id': transaction_id,
            'timestamp': timestamp,
            'type': 'TRANSFER_OUT',
            'amount': amount,
            'balance_after': from_balance_after,
            'description': f'Transferred ${amount:.2f} to account {to_id}',
            'metadata': {'partner_id': to_id}
        }
        self._add_transaction(from_id, from_transaction)

        to_transaction = {
            'id': str(uuid.uuid4()),
            'timestamp': timestamp,
            'type': 'TRANSFER_IN',
            'amount': amount,
            'balance_after': to_balance_after,
            'description': f'Received ${amount:.2f} from account {from_id}',
            'metadata': {'partner_id': from_id}
        }
        self._add_transaction(to_id, to_transaction)

        return transaction_id

    def add_interest_transaction(self, account_id, amount, balance_after):
        transaction_id = self.generate_id()
        timestamp = datetime.now()
        transaction = {
            'id': transaction_id,
            'timestamp': timestamp,
            'type': 'INTEREST',
            'amount': amount,
            'balance_after': balance_after,
            'description': f'Applied interest: ${amount:.2f}',
            'metadata': {'rate': amount / Decimal('0') if Decimal('0') > 0 else 0}
        }
        self._add_transaction(account_id, transaction)

    def add_close_transaction(self, account_id, balance_after):
        transaction_id = self.generate_id()
        timestamp = datetime.now()
        transaction = {
            'id': transaction_id,
            'timestamp': timestamp,
            'type': 'CLOSE',
            'amount': -balance_after,
            'balance_after': 0,
            'description': 'Account closed',
            'metadata': {}
        }
        self._add_transaction(account_id, transaction)

    def get_history(self, account_id):
        return self._transactions.get(account_id, [])

    def get_existing_transfer(self, idempotency_key, from_id, to_id, amount):
        return self._idempotency_map.get(idempotency_key)

    def record_idempotency_key(self, idempotency_key, transfer_id, from_id, to_id, amount):
        self._idempotency_map[idempotency_key] = {
            'transfer_id': transfer_id,
            'from_id': from_id,
            'to_id': to_id,
            'amount': amount
        }

    def _add_transaction(self, account_id, transaction):
        if account_id not in self._transactions:
            self._transactions[account_id] = []
        self._transactions[account_id].append(transaction)

    def _cleanup(self):
        pass
