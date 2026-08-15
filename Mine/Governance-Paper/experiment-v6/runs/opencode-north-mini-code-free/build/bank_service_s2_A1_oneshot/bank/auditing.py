"""
Immutable transaction logging and auditing module.

Provides immutable transaction records and timestamping services.
"""

from datetime import datetime
from typing import Optional, Dict, List
from .core import Transaction, TransactionType
from .exceptions import BankingError


class TransactionLogger:
    """Imutable transaction logging service."""

    def __init__(self):
        self._transactions_by_id: Dict[str, Transaction] = {}
        self._idempotency_keys: Dict[str, str] = {}

    def log_transaction(
        self,
        account_id: str,
        type: TransactionType,
        amount: float,
        description: str,
        transaction_id: str,
        reference_id: Optional[str] = None,
    ) -> Transaction:
        transaction = Transaction(
            id=transaction_id,
            account_id=account_id,
            type=type,
            amount=amount,
            timestamp=datetime.now(),
            description=description,
            reference_id=reference_id,
        )

        self._transactions_by_id[transaction_id] = transaction

        if reference_id:
            self._idempotency_keys[reference_id] = transaction_id

        return transaction

    def get_transaction(self, transaction_id: str) -> Optional[Transaction]:
        return self._transactions_by_id.get(transaction_id)

    def is_duplicate_idempotency_key(self, idempotency_key: str) -> bool:
        return idempotency_key in self._idempotency_keys

    def get_transaction_id_for_idempotency_key(self, idempotency_key: str) -> Optional[str]:
        return self._idempotency_keys.get(idempotency_key)

    def get_all_transactions(self) -> List[Transaction]:
        return list(self._transactions_by_id.values())

    def get_transactions_for_account(self, account_id: str) -> List[Transaction]:
        return [
            tx for tx in self._transactions_by_id.values() if tx.account_id == account_id
        ]

    def clear(self):
        self._transactions_by_id.clear()
        self._idempotency_keys.clear()


class TransactionFactory:
    """Factory for creating transactions with proper descriptions."""

    @staticmethod
    def create_deposit_transaction(
        transaction_id: str,
        account_id: str,
        amount: float,
        reference_id: Optional[str] = None,
    ) -> Transaction:
        return Transaction(
            id=transaction_id,
            account_id=account_id,
            type=TransactionType.DEPOSIT,
            amount=amount,
            timestamp=datetime.now(),
            description=f"Deposit of ${amount:.2f}",
            reference_id=reference_id,
        )

    @staticmethod
    def create_withdraw_transaction(
        transaction_id: str,
        account_id: str,
        amount: float,
        reference_id: Optional[str] = None,
    ) -> Transaction:
        return Transaction(
            id=transaction_id,
            account_id=account_id,
            type=TransactionType.WITHDRAW,
            amount=amount,
            timestamp=datetime.now(),
            description=f"Withdrawal of ${amount:.2f}",
            reference_id=reference_id,
        )

    @staticmethod
    def create_transfer_in_transaction(
        transaction_id: str,
        account_id: str,
        amount: float,
        from_account_id: str,
    ) -> Transaction:
        return Transaction(
            id=transaction_id,
            account_id=account_id,
            type=TransactionType.TRANSFER_IN,
            amount=amount,
            timestamp=datetime.now(),
            description=f"Transfer from {from_account_id} of ${amount:.2f}",
        )

    @staticmethod
    def create_transfer_out_transaction(
        transaction_id: str,
        account_id: str,
        amount: float,
        to_account_id: str,
    ) -> Transaction:
        return Transaction(
            id=transaction_id,
            account_id=account_id,
            type=TransactionType.TRANSFER_OUT,
            amount=amount,
            timestamp=datetime.now(),
            description=f"Transfer to {to_account_id} of ${amount:.2f}",
        )

    @staticmethod
    def create_interest_transaction(
        transaction_id: str,
        account_id: str,
        amount: float,
        rate: float,
    ) -> Transaction:
        return Transaction(
            id=transaction_id,
            account_id=account_id,
            type=TransactionType.INTEREST,
            amount=amount,
            timestamp=datetime.now(),
            description=f"Interest accrual at {rate * 100:.2f}% of balance",
        )

    @staticmethod
    def create_close_transaction(
        transaction_id: str,
        account_id: str,
        closing_balance: float,
    ) -> Transaction:
        return Transaction(
            id=transaction_id,
            account_id=account_id,
            type=TransactionType.CLOSE,
            amount=closing_balance,
            timestamp=datetime.now(),
            description="Account closed",
        )