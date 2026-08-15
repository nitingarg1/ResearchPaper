"""
In-memory storage for bank accounts and transactions.
Manages ACID compliance for all operations with thread safety.
"""

import threading
from typing import Dict, List, Optional
from decimal import Decimal
from datetime import datetime

from transaction import Transaction
from account import Account


class BankStorage:
    """
    Thread-safe in-memory storage for bank system data.
    Maintains accounts and transaction history.
    """

    def __init__(self):
        self._accounts: Dict[int, Account] = {}
        self._transactions: Dict[int, List[Transaction]] = {}
        self._next_account_id: int = 1
        self._next_transaction_id: int = 1
        self._lock = threading.RLock()

    def open_account(self, owner: str, kind: str) -> int:
        """Create a new account and return its ID."""
        with self._lock:
            account_id = self._next_account_id
            self._next_account_id += 1
            account = Account(account_id, owner, kind)
            self._accounts[account_id] = account
            self._transactions[account_id] = []
            return account_id

    def get_account(self, account_id: int) -> Account:
        """Retrieve an account by ID."""
        with self._lock:
            if account_id not in self._accounts:
                raise KeyError(f"Account {account_id} does not exist")
            return self._accounts[account_id]

    def close_account(self, account_id: int):
        """Remove an account if balance is 0."""
        with self._lock:
            account = self._accounts.pop(account_id, None)
            if account is None:
                raise KeyError(f"Account {account_id} does not exist")
            if account.balance != 0:
                self._accounts[account_id] = account
                raise ValueError(f"Cannot close account {account_id}: balance is not 0")
            self._transactions.pop(account_id, None)

    def deposit(self, account_id: int, amount: Decimal) -> Transaction:
        """Deposit funds to an account."""
        transaction = self._create_transaction(
            account_id, amount, "deposit"
        )
        self._add_transaction_to_history(account_id, transaction)
        self._update_account_balance(account_id, amount)
        return transaction

    def withdraw(self, account_id: int, amount: Decimal) -> Transaction:
        """Withdraw funds from an account."""
        account = self.get_account(account_id)
        account.validate_sufficient_funds(amount)
        account.validate_daily_withdraw_limit(amount)

        transaction = self._create_transaction(
            account_id, -amount, "withdraw"
        )
        self._add_transaction_to_history(account_id, transaction)
        self._update_account_balance(account_id, -amount)
        return transaction

    def transfer(self, from_id: int, to_id: int, amount: Decimal,
                 idempotency_key: Optional[str] = None) -> Transaction:
        """Transfer funds between accounts."""
        if from_id == to_id:
            raise ValueError("Cannot transfer to/from the same account")

        account_from = self.get_account(from_id)
        account_to = self.get_account(to_id)

        account_from.validate_sufficient_funds(amount)
        account_from.validate_daily_withdraw_limit(amount)

        if idempotency_key:
            self._validate_idempotency(idempotency_key, from_id, to_id, amount)

        transaction_out = self._create_transaction(
            from_id, -amount, "transfer_out"
        )
        transaction_in = self._create_transaction(
            to_id, amount, "transfer_in"
        )

        self._add_transaction_to_history(from_id, transaction_out)
        self._add_transaction_to_history(to_id, transaction_in)

        self._update_account_balance(from_id, -amount)
        self._update_account_balance(to_id, amount)

        return transaction_out

    def accrue_interest(self, account_id: int, rate: Decimal) -> Transaction:
        """Accrue interest to a savings account."""
        account = self.get_account(account_id)
        if account.kind != "savings":
            raise ValueError("Interest accrual only allowed for savings accounts")

        interest = account.balance * rate
        transaction = self._create_transaction(
            account_id, interest, "interest_accrual", metadata={"rate": rate}
        )
        self._add_transaction_to_history(account_id, transaction)
        self._update_account_balance(account_id, interest)
        return transaction

    def get_transactions(self, account_id: int) -> List[Transaction]:
        """Get all transactions for an account."""
        with self._lock:
            return self._transactions.get(account_id, []).copy()

    def update_daily_withdraw_limit(self, account_id: int, limit: Decimal):
        """Set daily withdrawal limit for an account."""
        account = self.get_account(account_id)
        account.daily_withdraw_limit = limit

    def get_total_assets(self) -> Decimal:
        """Get the sum of all account balances."""
        with self._lock:
            return sum(acc.balance for acc in self._accounts.values())

    def _create_transaction(self, account_id: int, amount: Decimal,
                            transaction_type: str, metadata: Optional[Dict] = None) -> Transaction:
        """Create a new transaction."""
        with self._lock:
            transaction_id = self._next_transaction_id
            self._next_transaction_id += 1
            transaction = Transaction(
                transaction_id, account_id, amount,
                transaction_type, datetime.now(), metadata
            )
            return transaction

    def _add_transaction_to_history(self, account_id: int,
                                    transaction: Transaction):
        """Add a transaction to an account's history."""
        with self._lock:
            self._transactions[account_id].append(transaction)

    def _update_account_balance(self, account_id: int, delta: Decimal):
        """Update account balance by delta."""
        with self._lock:
            account = self._accounts[account_id]
            account.balance += delta

    def _validate_idempotency(self, idempotency_key: str, from_id: int,
                              to_id: int, amount: Decimal):
        """Validate idempotency for a transfer."""
        for account_id in [from_id, to_id]:
            for transaction in self._transactions.get(account_id, []):
                if (transaction.metadata and
                    transaction.metadata.get("idempotency_key") == idempotency_key and
                    transaction.amount == -amount):
                    raise ValueError(f"Duplicate transfer with idempotency key {idempotency_key}")
