"""
Services for the bank package.

Provides business logic service layer that coordinates operations and helper functions.
"""

from typing import List, Dict, Optional
from .core import Account, AccountKind, Transaction, TransactionType
from .exceptions import *
from .validations import *
from .auditing import TransactionFactory
from .persistence import InMemoryDatabase
from .constants import ACCOUNT_ID_PREFIX, TRANSACTION_ID_PREFIX


class BankingService:
    """Service layer for banking operations."""

    def __init__(self, database: InMemoryDatabase):
        self._database = database

    def execute_transaction(self, transaction: Transaction) -> Transaction:
        """Execute a single transaction."""
        account = self._database.get_account(transaction.account_id)

        if transaction.type == TransactionType.DEPOSIT:
            account.add_to_balance(transaction.amount)
        elif transaction.type == TransactionType.WITHDRAW:
            account.subtract_from_balance(transaction.amount)
            account.record_daily_withdrawal(transaction.amount)
        elif transaction.type == TransactionType.TRANSFER_IN:
            account.add_to_balance(transaction.amount)
        elif transaction.type == TransactionType.TRANSFER_OUT:
            account.subtract_from_balance(transaction.amount)
            account.record_daily_withdrawal(transaction.amount)
        elif transaction.type == TransactionType.INTEREST:
            account.add_to_balance(transaction.amount)

        account.add_transaction(transaction)
        self._database.update_account(account.id, account.__dict__)
        self._database.log_transaction(transaction)

        return transaction

    def find_transaction(self, transaction_id: str) -> Optional[Transaction]:
        """Find a transaction by ID."""
        return self._database.get_transaction(transaction_id)

    def get_transaction_history(self, account_id: str) -> List[Transaction]:
        """Get transaction history for an account."""
        return self._database.get_transaction_history(account_id)

    def get_account_balance(self, account_id: str) -> float:
        """Get the balance of an account."""
        return self._database.get_account_balance(account_id)

    def get_all_account_balances(self) -> Dict[str, float]:
        """Get all account balances."""
        balances = {}
        for account_id in self._database.get_account_ids():
            balances[account_id] = self.get_account_balance(account_id)
        return balances

    def validate_account_exists(self, account_id: str, error_context=None):
        """Validate that an account exists."""
        validate_account_exists(account_id, self._database, error_context)

    def validate_account_not_closed(self, account_id: str, error_context=None):
        """Validate that an account is not closed."""
        account = self._database.get_account(account_id)
        validate_account_not_closed(account_id, account, error_context)

    def validate_account_closed(self, account_id: str):
        """Validate that an account is closed."""
        if not self._database.is_account_closed(account_id):
            raise InvalidAccountError(
                f"Account {account_id} must be closed to perform this operation",
                account_id,
                "is_closed",
                True,
            )

    def validate_account_not_closed_for_operation(self, account_id: str, operation: str):
        """Validate that an account is not closed for a specific operation."""
        account = self._database.get_account(account_id)
        if account.is_closed:
            raise AccountClosedError(
                f"Cannot {operation} on a closed account {account_id}", account_id
            )

    def validate_account_kind(self, account_id: str, expected_kind: AccountKind):
        """Validate that an account has a specific kind."""
        account = self._database.get_account(account_id)
        if account.kind != expected_kind:
            raise InvalidAccountError(
                f"Account {account_id} must be {expected_kind.value} for this operation",
                account_id,
                "kind",
                expected_kind.value,
            )

    def reset_daily_limits(self):
        """Reset daily limits for all accounts."""
        for account_id in self._database.get_account_ids():
            account = self._database.get_account(account_id)
            self._database.update_account(account_id, {"daily_withdrawn_today": 0.0})

    def get_total_assets(self) -> float:
        """Get the total assets across all accounts."""
        return sum(self.get_all_account_balances().values())

    def generate_account_id(self) -> str:
        """Generate a unique account ID."""
        import uuid
        return f"{ACCOUNT_ID_PREFIX}{uuid.uuid4().hex[:8]}"

    def generate_transaction_id(self) -> str:
        """Generate a unique transaction ID."""
        import uuid
        return f"{TRANSACTION_ID_PREFIX}{uuid.uuid4().hex[:8]}"


def create_transaction_id(prefix: str = TRANSACTION_ID_PREFIX) -> str:
    """Create a transaction ID."""
    import uuid
    return f"{prefix}{uuid.uuid4().hex[:8]}"


def create_account_id(prefix: str = ACCOUNT_ID_PREFIX) -> str:
    """Create an account ID."""
    import uuid
    return f"{prefix}{uuid.uuid4().hex[:8]}"