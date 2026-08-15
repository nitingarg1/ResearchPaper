"""
Main banking service class that manages all accounts and operations.
Provides a complete in-memory banking API with validation and audit trails.
"""

import uuid
from datetime import datetime, timezone, date
from typing import Dict, List, Optional, Union

from .accounts import Account
from .transactions import Transaction, TRANSACTION_TYPES
from .limits import DailyWithdrawalsTracker


class Bank:
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.transactions: Dict[str, Transaction] = {}
        self.used_idempotency_keys: Dict[str, str] = {}
        self.daily_withdrawals_tracker = DailyWithdrawalsTracker()

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        if kind not in ['checking', 'savings']:
            raise ValueError("kind must be 'checking' or 'savings'")
        account = Account(owner, kind)
        self.accounts[account.id] = account
        self._record_system_transaction(
            TRANSACTION_TYPES['account_open'],
            account_id=account.id,
            details={'owner': owner, 'kind': kind},
            amount=0.0
        )
        return account.id

    def deposit(self, account_id: str, amount: float):
        account = self._validate_account_exists(account_id)
        if amount <= 0:
            raise ValueError("deposit amount must be positive")
        account.balance += amount
        self._record_transaction(
            TRANSACTION_TYPES['deposit'],
            account_id,
            amount,
            {'from': account_id, 'amount': amount}
        )

    def withdraw(self, account_id: str, amount: float):
        account = self._validate_account_exists(account_id)
        if amount <= 0:
            raise ValueError("withdrawal amount must be positive")
        if amount > account.balance:
            raise ValueError("insufficient funds")

        daily_total = self.daily_withdrawals_tracker.get_daily_total(
            account_id, date.today()
        )
        if daily_total + amount > account.daily_withdraw_limit:
            raise ValueError("daily withdrawal limit exceeded")

        self.daily_withdrawals_tracker.add_withdrawal(
            account_id, date.today(), amount
        )
        account.balance -= amount
        self._record_transaction(
            TRANSACTION_TYPES['withdraw'],
            account_id,
            -amount,
            {'to': account_id, 'amount': amount}
        )

    def balance(self, account_id: str) -> float:
        account = self._validate_account_exists(account_id)
        return account.balance

    def transfer(self, from_id: str, to_id: str, amount: float, idempotency_key: Optional[str] = None):
        if amount <= 0:
            raise ValueError("transfer amount must be positive")

        if idempotency_key:
            if idempotency_key in self.used_idempotency_keys:
                raise ValueError("duplicate transfer (idempotency violation)")

        account_from = self._validate_account_exists(from_id)
        account_to = self._validate_account_exists(to_id)
        if from_id != to_id and amount > account_from.balance:
            raise ValueError("insufficient funds")

        account_from.balance -= amount
        account_to.balance += amount

        details = {
            'from': from_id,
            'to': to_id,
            'amount': amount,
            'idempotency_key': idempotency_key
        }

        self._record_transaction(
            TRANSACTION_TYPES['transfer'],
            from_id,
            -amount,
            details
        )
        self._record_transaction(
            TRANSACTION_TYPES['transfer'],
            to_id,
            amount,
            details
        )

        if idempotency_key:
            self.used_idempotency_keys[idempotency_key] = details

    def history(self, account_id: str) -> List[dict]:
        account = self._validate_account_exists(account_id)
        return [t.to_dict() for t in account.transactions]

    def set_daily_withdraw_limit(self, account_id: str, limit: float):
        account = self._validate_account_exists(account_id)
        if limit < 0:
            raise ValueError("daily withdraw limit cannot be negative")
        account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate: float):
        account = self._validate_account_exists(account_id)
        if account.kind != 'savings':
            raise ValueError("interest can only be applied to savings accounts")

        from .interest import calculate_interest_amount
        interest_amount = calculate_interest_amount(account.balance, rate)

        account.balance += interest_amount

        details = {'account_id': account_id, 'rate': rate, 'type': 'interest'}

        self._record_transaction(
            TRANSACTION_TYPES['interest'],
            account_id,
            interest_amount,
            details
        )

    def statement(self, account_id: str) -> dict:
        account = self._validate_account_exists(account_id)
        if not account.transactions:
            raise ValueError("no transactions for this account")

        transactions = account.transactions
        opening_balance = 0.0
        closing_balance = account.balance
        transaction_dicts = [t.to_dict() for t in transactions]

        return {
            'opening': opening_balance,
            'closing': closing_balance,
            'transactions': transaction_dicts
        }

    def total_assets(self) -> float:
        total = 0.0
        for account in self.accounts.values():
            total += account.balance
        return total

    def close_account(self, account_id: str):
        account = self._validate_account_exists(account_id)
        if account.balance != 0:
            raise ValueError("cannot close account with non-zero balance")
        self._record_system_transaction(
            TRANSACTION_TYPES['account_close'],
            account_id=account_id,
            details={},
            amount=0.0
        )
        del self.accounts[account_id]

    def _validate_account_exists(self, account_id: str) -> Account:
        account = self.accounts.get(account_id)
        if not account:
            raise ValueError("account does not exist")
        return account

    def _record_transaction(
        self, 
        transaction_type: int, 
        account_id: str, 
        amount: float, 
        details: dict
    ):
        transaction = Transaction.create(
            transaction_type,
            account_id,
            amount,
            details,
            self._get_next_balance(account_id)
        )
        self.transactions[transaction.id] = transaction
        self.accounts[account_id].transactions.append(transaction)

    def _record_system_transaction(
        self, 
        transaction_type: int, 
        account_id: str, 
        details: dict, 
        amount: float
    ):
        transaction = Transaction.create(
            transaction_type,
            account_id,
            amount,
            details,
            self._get_next_balance(account_id)
        )
        self.transactions[transaction.id] = transaction
        self.accounts[account_id].transactions.append(transaction)

    def _get_next_balance(self, account_id: str) -> float:
        account = self.accounts.get(account_id)
        if account:
            return account.balance
        return 0.0