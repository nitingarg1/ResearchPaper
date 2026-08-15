"""Transaction Recording and Audit Trail Management

This module manages transaction recording, timestamp generation,
and handles audit trail requirements including idempotency key tracking.
"""

import datetime
from typing import Dict, List, Optional


class TransactionManager:
    """Manages transaction recording, timestamps, and audit trail.

    Handles:
    - Transaction recording and serialization
    - Timestamp generation
    - Audit trail requirements
    - Idempotency key tracking
    """

    def __init__(self):
        self.transactions_by_account: Dict[str, List[Dict]] = {}
        self.idempotency_keys: Dict[str, Dict] = {}

    def record_transaction(
        self,
        account_id: str,
        transaction_type: str,
        amount: float,
        counterparty_account_id: Optional[str] = None,
        details: Optional[Dict] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict:
        """Record a transaction for an account.

        Args:
            account_id: Account identifier
            transaction_type: Type of transaction ('deposit', 'withdraw', 'transfer', 'interest', 'close')
            amount: Transaction amount (positive float)
            counterparty_account_id: Other account involved (for transfers)
            details: Additional transaction metadata
            idempotency_key: Optional key to prevent duplicate transactions

        Returns:
            The recorded transaction dictionary

        Raises:
            ValueError: If idempotency_key is provided and already exists
        """
        if idempotency_key and self._is_idempotent(idempotency_key):
            raise ValueError(f"Idempotency key '{idempotency_key}' already used")

        timestamp = datetime.datetime.now().isoformat()
        transaction = {
            'type': transaction_type,
            'timestamp': timestamp,
            'amount': float(amount),
            'account_id': account_id,
            'counterparty_account_id': counterparty_account_id,
            'details': details or {},
            'idempotency_key': idempotency_key,
        }

        if account_id not in self.transactions_by_account:
            self.transactions_by_account[account_id] = []

        self.transactions_by_account[account_id].append(transaction)

        if idempotency_key:
            self.idempotency_keys[idempotency_key] = {
                'account_id': account_id,
                'type': transaction_type,
                'amount': float(amount),
                'counterparty_account_id': counterparty_account_id,
                'timestamp': timestamp,
            }

        return transaction.copy()

    def _is_idempotent(self, idempotency_key: str) -> bool:
        """Check if an idempotency key has already been used."""
        return idempotency_key in self.idempotency_keys

    def get_transactions(self, account_id: str) -> List[Dict]:
        """Get all transactions for an account.

        Args:
            account_id: Account identifier

        Returns:
            Copy of transaction records for the account
        """
        if account_id not in self.transactions_by_account:
            return []
        return [t.copy() for t in self.transactions_by_account[account_id]]

    def get_transactions_today(self, account_id: str) -> List[Dict]:
        """Get transactions for an account for today only.

        Args:
            account_id: Account identifier

        Returns:
            Copy of today's transaction records
        """
        transactions = self.get_transactions(account_id)
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        return [t.copy() for t in transactions if t['timestamp'].startswith(today)]

    def can_reuse_idempotency_key(self, idempotency_key: str, hours: int = 24) -> bool:
        """Check if an idempotency key can be reused after the specified hours.

        Args:
            idempotency_key: The idempotency key to check
            hours: Hours after which the key can be reused (default: 24)

        Returns:
            True if the key has expired and can be reused, False otherwise
        """
        if idempotency_key not in self.idempotency_keys:
            return True

        key_data = self.idempotency_keys[idempotency_key]
        timestamp_str = key_data['timestamp']
        transaction_time = datetime.datetime.fromisoformat(timestamp_str)
        now = datetime.datetime.now()
        elapsed = (now - transaction_time).total_seconds() / 3600

        return elapsed >= hours

    def cleanup_expired_idempotency_keys(self, hours: int = 24):
        """Remove idempotency keys that have expired.

        Args:
            hours: Hours after which keys expire (default: 24)
        """
        current_time = datetime.datetime.now()
        expired_keys = []

        for key, key_data in self.idempotency_keys.items():
            timestamp_str = key_data['timestamp']
            transaction_time = datetime.datetime.fromisoformat(timestamp_str)
            elapsed = (current_time - transaction_time).total_seconds() / 3600
            if elapsed >= hours:
                expired_keys.append(key)

        for key in expired_keys:
            del self.idempotency_keys[key]

    def get_account_ids(self) -> List[str]:
        """Get list of all account IDs with transactions."""
        return list(self.transactions_by_account.keys())