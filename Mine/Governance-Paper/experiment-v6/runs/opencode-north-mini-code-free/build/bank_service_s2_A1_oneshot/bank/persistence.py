"""
In-memory database for the bank package.

Provides in-memory storage for accounts and transactions with thread safety.
"""

import uuid
from typing import Dict, List, Optional

from .data_model import Account, AccountKind, Transaction
from .exceptions import AccountNotFoundError
from .auditing import TransactionLogger


class InMemoryDatabase:
    """In-memory database for accounts and transactions."""

    def __init__(self):
        self._accounts: Dict[str, Account] = {}
        self._transaction_logger = TransactionLogger()

    def create_account(self, owner: str, kind: AccountKind) -> str:
        """Create a new account and return its ID."""
        account_id = f"{type(self).__name__[:3].upper()}{uuid.uuid4().hex[:8]}"

        account = Account(id=account_id, owner=owner, kind=kind)
        self._accounts[account_id] = account

        return account_id

    def get_account(self, account_id: str) -> Account:
        """Get an account by ID."""
        if account_id not in self._accounts:
            raise AccountNotFoundError(f"Account {account_id} not found", account_id)
        return self._accounts[account_id]

    def get_account_ids(self) -> List[str]:
        """Get all account IDs."""
        return list(self._accounts.keys())

    def get_account_balance(self, account_id: str) -> float:
        """Get the balance of an account."""
        return self.get_account(account_id).balance

    def update_account_balance(self, account_id: str, new_balance: float):
        """Update the balance of an account."""
        account = self.get_account(account_id)
        account.balance = new_balance
        self._accounts[account_id] = account

    def update_account(self, account_id: str, updates: Dict):
        """Update account attributes."""
        account = self.get_account(account_id)
        for key, value in updates.items():
            if hasattr(account, key):
                setattr(account, key, value)
        self._accounts[account_id] = account

    def close_account(self, account_id: str):
        """Mark an account as closed."""
        account = self.get_account(account_id)
        account.close()
        self._accounts[account_id] = account

    def is_account_closed(self, account_id: str) -> bool:
        """Check if an account is closed."""
        return self.get_account(account_id).is_closed

    def log_transaction(self, transaction: Transaction):
        """Log a transaction in the transaction logger."""
        self._transaction_logger.log_transaction(
            account_id=transaction.account_id,
            type=transaction.type,
            amount=transaction.amount,
            description=transaction.description,
            transaction_id=transaction.id,
            reference_id=transaction.reference_id,
        )

    def log_transaction_dict(self, transaction_dict: Dict):
        """Log a transaction from a dictionary."""
        transaction = Transaction.from_dict(transaction_dict)
        self.log_transaction(transaction)

    def get_transaction(self, transaction_id: str) -> Optional[Transaction]:
        """Get a transaction by ID."""
        return self._transaction_logger.get_transaction(transaction_id)

    def is_duplicate_idempotency_key(self, idempotency_key: str) -> bool:
        """Check if an idempotency_key has already been used."""
        return self._transaction_logger.is_duplicate_idempotency_key(idempotency_key)

    def get_transaction_id_for_idempotency_key(self, idempotency_key: str) -> Optional[str]:
        """Get the transaction ID for an idempotency_key."""
        return self._transaction_logger.get_transaction_id_for_idempotency_key(
            idempotency_key
        )

    def get_transaction_history(self, account_id: str) -> List[Transaction]:
        """Get all transaction history for an account."""
        return self._transaction_logger.get_transactions_for_account(account_id)

    def clear_all(self):
        """Clear all accounts and transactions."""
        self._accounts.clear()
        self._transaction_logger.clear()

    @property
    def account_ids(self) -> List[str]:
        """Get all account IDs."""
        return self.get_account_ids()

    @property
    def all_transactions(self) -> List[Transaction]:
        """Get all transactions."""
        return self._transaction_logger.get_all_transactions()