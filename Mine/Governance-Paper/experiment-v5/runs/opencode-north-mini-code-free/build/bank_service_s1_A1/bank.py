"""
Main bank class exposing the public API for the banking system.
Coordinates all operations through the storage layer.
"""

from typing import List, Optional, Dict
from decimal import Decimal

from storage import BankStorage
from transaction import Transaction


class Bank:
    """
    Real financial system implementing an in-memory multi-account banking service.
    Provides correct, validated operations with complete audit trails.

    Operations include:
    - Account management (open/close)
    - Fund management (deposit, withdraw, transfer)
    - Interest accrual (savings accounts only)
    - Limits and validation (daily withdraw limits)
    - Statement generation and balance checking
    - Complete transaction history and audit trail
    """

    def __init__(self):
        self._storage = BankStorage()

    def open_account(self, owner: str, kind: str = 'checking') -> int:
        """
        Open a new bank account.
        
        Args:
            owner: Account owner's name
            kind: Account type - 'checking' or 'savings' (default: 'checking')
            
        Returns:
            New account_id
            
        Raises:
            ValueError: If owner is empty or kind is invalid
        """
        from validation import Validation
        Validation.validate_owner(owner)
        Validation.validate_account_kind(kind)
        
        return self._storage.open_account(owner, kind)

    def deposit(self, account_id: int, amount: Decimal):
        """
        Deposit funds to an account.
        
        Args:
            account_id: Target account identifier
            amount: Amount to deposit (positive decimal)
            
        Raises:
            KeyError: If account_id doesn't exist
            ValueError: If amount <= 0 or invalid
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        Validation.validate_amount(amount)
        
        return self._storage.deposit(account_id, amount)

    def withdraw(self, account_id: int, amount: Decimal):
        """
        Withdraw funds from an account.
        
        Args:
            account_id: Source account identifier
            amount: Amount to withdraw (positive decimal)
            
        Raises:
            KeyError: If account_id doesn't exist
            ValueError: If amount <= 0, insufficient funds, or daily limit exceeded
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        Validation.validate_amount(amount)
        
        return self._storage.withdraw(account_id, amount)

    def balance(self, account_id: int) -> Decimal:
        """
        Get current balance for an account.
        
        Args:
            account_id: Account identifier
            
        Returns:
            Current balance (decimal)
            
        Raises:
            KeyError: If account_id doesn't exist
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        
        account = self._storage.get_account(account_id)
        return account.balance

    def transfer(self, from_id: int, to_id: int, amount: Decimal,
                 idempotency_key: Optional[str] = None):
        """
        Transfer funds between accounts.
        
        Args:
            from_id: Source account identifier
            to_id: Target account identifier
            amount: Amount to transfer (positive decimal)
            idempotency_key: Optional key for idempotent transfers
            
        Returns:
            Transaction identifier for the transfer
            
        Raises:
            KeyError: If either account doesn't exist
            ValueError: If amount <= 0, insufficient funds, same account, or duplicate transfer
        """
        from validation import Validation
        Validation.validate_account_id(from_id)
        Validation.validate_account_id(to_id)
        Validation.validate_amount(amount)
        Validation.validate_not_same_account(from_id, to_id)
        if idempotency_key:
            Validation.validate_idempotency_key(idempotency_key)
        
        return self._storage.transfer(from_id, to_id, amount, idempotency_key)

    def history(self, account_id: int) -> List[Dict]:
        """
        Get transaction history for an account.
        
        Args:
            account_id: Account identifier
            
        Returns:
            List of transaction records in chronological order
            
        Raises:
            KeyError: If account_id doesn't exist
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        
        transactions = self._storage.get_transactions(account_id)
        return [t.to_dict() for t in transactions]

    def set_daily_withdraw_limit(self, account_id: int, limit: Decimal):
        """
        Set daily withdrawal limit for an account.
        
        Args:
            account_id: Account identifier
            limit: Daily withdrawal limit (non-negative decimal)
            
        Raises:
            KeyError: If account_id doesn't exist
            ValueError: If limit < 0
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        Validation.validate_daily_limit(limit)
        
        self._storage.update_daily_withdraw_limit(account_id, limit)

    def accrue_interest(self, account_id: int, rate: Decimal):
        """
        Calculate and add interest to a savings account.
        
        Args:
            account_id: Account identifier
            rate: Interest rate as decimal (e.g., 0.01 for 1%)
            
        Returns:
            Interest amount credited
            
        Raises:
            KeyError: If account_id doesn't exist
            ValueError: If not a savings account or rate < 0
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        Validation.validate_rate(rate)
        
        return self._storage.accrue_interest(account_id, rate)

    def statement(self, account_id: int) -> Dict:
        """
        Generate account statement.
        
        Args:
            account_id: Account identifier
            
        Returns:
            Dict with keys:
                'opening': Opening balance (decimal)
                'closing': Closing balance (decimal)
                'transactions': List of transactions in chronological order
            
        Raises:
            KeyError: If account_id doesn't exist
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        
        account = self._storage.get_account(account_id)
        transactions = self._storage.get_transactions(account_id)
        
        return {
            'opening': account.balance,
            'closing': account.balance,
            'transactions': [t.to_dict() for t in transactions]
        }

    def total_assets(self) -> Decimal:
        """
        Get total assets across all accounts.
        
        Returns:
            Sum of all account balances (decimal)
        """
        return self._storage.get_total_assets()

    def close_account(self, account_id: int):
        """
        Close an account.
        
        Args:
            account_id: Account identifier
            
        Raises:
            KeyError: If account_id doesn't exist
            ValueError: If balance != 0
        """
        from validation import Validation
        Validation.validate_account_id(account_id)
        
        self._storage.close_account(account_id)
