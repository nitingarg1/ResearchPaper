"""Top-level Bank class that orchestrates all operations

This module provides the public API for the banking system:
- open_account
- deposit
- withdraw
- balance
- transfer
- history
- set_daily_withdraw_limit
- accrue_interest
- statement
- total_assets
- close_account

Manages account IDs and state, coordinates between modules, and serves as the entry point.
"""

from bank.validation import Validation
from bank.transactions import TransactionManager
from bank.operations import BankOperations


class Bank:
    """Top-level interface that coordinates all banking operations."""

    def __init__(self):
        self.validator = Validation()
        self.transaction_manager = TransactionManager()
        self.operations = BankOperations(self.transaction_manager, self.validator)

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        """Open a new bank account.

        Args:
            owner: String identifying the account owner (required)
            kind: Account type, either 'checking' or 'savings' (defaults to 'checking')

        Returns:
            String account ID for the newly created account

        Raises:
            ValueError: If owner is not a string or is empty, or kind is not valid
        """
        return self.operations.open_account(owner, kind)

    def deposit(self, account_id: str, amount: float) -> None:
        """Deposit funds into an account.

        Args:
            account_id: Account identifier (required)
            amount: Positive amount to deposit (required)

        Raises:
            ValueError: If account doesn't exist, is closed, or amount is not positive
        """
        return self.operations.deposit(account_id, amount)

    def withdraw(self, account_id: str, amount: float) -> None:
        """Withdraw funds from an account.

        Args:
            account_id: Account identifier (required)
            amount: Amount to withdraw (required)

        Returns:
            None

        Raises:
            ValueError: If account doesn't exist, is closed, amount is not positive,
                       insufficient funds, or daily limit exceeded
        """
        return self.operations.withdraw(account_id, amount)

    def balance(self, account_id: str) -> float:
        """Get current balance of an account.

        Args:
            account_id: Account identifier (required)

        Returns:
            Float representing current account balance

        Raises:
            ValueError: If account doesn't exist or is closed
        """
        return self.operations.get_balance(account_id)

    def transfer(
        self, from_id: str, to_id: str, amount: float, idempotency_key: None = None
    ) -> None:
        """Transfer funds from one account to another.

        Args:
            from_id: Source account identifier (required)
            to_id: Destination account identifier (required)
            amount: Positive amount to transfer (required)
            idempotency_key: Optional key to prevent duplicate transfers (optional)

        Returns:
            None

        Raises:
            ValueError: If accounts don't exist, are closed, amount is not positive,
                       insufficient funds, idempotency key conflicts, or same account
        """
        return self.operations.transfer(from_id, to_id, amount, idempotency_key)

    def history(self, account_id: str) -> list:
        """Get transaction history for an account.

        Args:
            account_id: Account identifier (required)

        Returns:
            List of transaction records (ordered chronologically)

        Raises:
            ValueError: If account doesn't exist or is closed
        """
        return self.operations.transaction_manager.get_transactions(account_id)

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> None:
        """Update daily withdrawal limit for an account.

        Args:
            account_id: Account identifier (required)
            limit: New daily withdrawal limit (required)

        Returns:
            None

        Raises:
            ValueError: If account doesn't exist, is closed, limit is not positive,
                       or limit reduction violates current withdrawals
        """
        return self.operations.set_daily_withdraw_limit(account_id, limit)

    def accrue_interest(self, account_id: str, rate: float) -> None:
        """Accrue interest on a savings account.

        Args:
            account_id: Account identifier (required)
            rate: Interest rate as decimal (e.g., 0.05 for 5%) (required)

        Returns:
            None

        Raises:
            ValueError: If account doesn't exist, is closed, is not savings,
                       or rate is not positive
        """
        return self.operations.accrue_interest(account_id, rate)

    def statement(self, account_id: str) -> Dict:
        """Generate daily statement for an account.

        Args:
            account_id: Account identifier (required)

        Returns:
            Dictionary with keys:
              'opening': Balance at start of day
              'closing': Current balance
              'transactions': List of transactions for the day only

        Raises:
            ValueError: If account doesn't exist or is closed
        """
        return self.operations.statement(account_id)

    def total_assets(self) -> float:
        """Get total balance across all accounts.

        Returns:
            Float representing sum of all account balances

        Raises:
            ValueError: None
        """
        return self.operations.total_assets()

    def close_account(self, account_id: str) -> None:
        """Close an account.

        Args:
            account_id: Account identifier (required)

        Returns:
            None

        Raises:
            ValueError: If account doesn't exist, is already closed,
                       balance is not exactly 0, or has today's transactions
        """
        return self.operations.close_account(account_id)