"""Core banking operations implementation

This module implements the core banking operations:
- deposits
- withdrawals
- transfers
- interest accrual
- account closure

It orchestrates account and transaction operations while applying
validation rules before state changes.
"""

import datetime
from typing import Dict
from bank.account import Account
from bank.transactions import TransactionManager
from bank.validation import Validation


class BankOperations:
    """Implements core banking operations with validation and audit trail."""

    def __init__(self, transaction_manager: TransactionManager, validator: Validation):
        self.transaction_manager = transaction_manager
        self.validator = validator
        self.accounts: Dict[str, Account] = {}
        self.account_sequence = 1

    def get_next_account_id(self) -> str:
        """Generate the next sequential account ID."""
        timestamp = datetime.datetime.now()
        account_id = Validation.generate_account_id(timestamp, self.account_sequence)
        self.account_sequence += 1
        return account_id

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        """Create a new account with initial balance of 0.

        Args:
            owner: Account holder name
            kind: Account type ('checking' or 'savings')

        Returns:
            String account ID for the newly created account

        Raises:
            ValidationError: If owner or kind is invalid
        """
        self.validator.is_non_empty_string(owner, 'owner')
        self.validator.is_valid_kind(kind)

        account_id = self.get_next_account_id()
        daily_withdraw_limit = 1000.0 if kind == 'checking' else 5000.0

        account = Account(
            account_id=account_id,
            owner=owner,
            kind=kind,
            balance=0.0,
            daily_withdraw_limit=daily_withdraw_limit,
        )

        self.accounts[account_id] = account

        self.transaction_manager.record_transaction(
            account_id=account_id,
            transaction_type='open',
            amount=0.0,
            details={'owner': owner, 'kind': kind},
        )

        return account_id

    def deposit(self, account_id: str, amount: float) -> None:
        """Increase account balance by specified amount.

        Args:
            account_id: Account identifier
            amount: Positive amount to deposit

        Raises:
            ValidationError: If account doesn't exist, is closed, or amount is invalid
        """
        account = self._get_account(account_id)
        self.validator.account_exists(self.accounts, account_id)
        self.validator.account_not_closed(account)
        self.validator.is_positive_amount(amount, 'amount')

        self._update_balance(account, amount)

        self.transaction_manager.record_transaction(
            account_id=account_id,
            transaction_type='deposit',
            amount=amount,
            details={'source': 'deposit'},
        )

        self._reset_daily_withdrawals_if_needed(account)

    def withdraw(self, account_id: str, amount: float) -> None:
        """Decrease account balance by specified amount.

        Args:
            account_id: Account identifier
            amount: Amount to withdraw

        Raises:
            ValidationError: If account invalid, amount invalid, or insufficient funds/limit
        """
        account = self._get_account(account_id)
        self.validator.account_exists(self.accounts, account_id)
        self.validator.account_not_closed(account)
        self.validator.is_positive_amount(amount, 'amount')
        self.validator.has_sufficient_balance(account, amount)
        self.validator.daily_limit_not_exceeded(account, amount)

        self._update_balance(account, -amount)

        self.transaction_manager.record_transaction(
            account_id=account_id,
            transaction_type='withdraw',
            amount=amount,
            details={'destination': 'withdraw'},
        )

        account.add_daily_withdrawal(
            datetime.datetime.now().strftime('%Y-%m-%d'), amount
        )

    def transfer(
        self, from_id: str, to_id: str, amount: float, idempotency_key: str = None
    ) -> None:
        """Transfer amount from one account to another.

        Args:
            from_id: Source account identifier
            to_id: Destination account identifier
            amount: Positive amount to transfer
            idempotency_key: Optional key to prevent duplicate transfers

        Raises:
            ValidationError: If any validation fails or idempotency key conflicts
        """
        self.validator.is_different_account(from_id, to_id)
        self.validator.is_positive_amount(amount, 'amount')

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)

        self.validator.account_exists(self.accounts, from_id)
        self.validator.account_not_closed(from_account)
        self.validator.account_exists(self.accounts, to_id)
        self.validator.account_not_closed(to_account)
        self.validator.has_sufficient_balance(from_account, amount)

        self.validator.idempotency_key_valid(
            self.transaction_manager, idempotency_key, from_id, to_id, amount
        )

        self._update_balance(from_account, -amount)
        self._update_balance(to_account, amount)

        self.transaction_manager.record_transaction(
            account_id=from_id,
            transaction_type='transfer',
            amount=amount,
            counterparty_account_id=to_id,
            details={'type': 'out'},
            idempotency_key=idempotency_key,
        )

        self.transaction_manager.record_transaction(
            account_id=to_id,
            transaction_type='transfer',
            amount=amount,
            counterparty_account_id=from_id,
            details={'type': 'in'},
        )

        today = datetime.datetime.now().strftime('%Y-%m-%d')
        from_account.add_daily_withdrawal(today, amount)
        to_account.add_daily_withdrawal(today, amount)

    def get_balance(self, account_id: str) -> float:
        """Get current balance of an account.

        Args:
            account_id: Account identifier

        Returns:
            Current account balance

        Raises:
            ValidationError: If account doesn't exist or is closed
        """
        self.validator.account_exists(self.accounts, account_id)
        account = self._get_account(account_id)
        self.validator.account_not_closed(account)

        return Validation.round_currency(account.balance)

    def accrue_interest(self, account_id: str, rate: float) -> None:
        """Apply interest to a savings account.

        Args:
            account_id: Account identifier
            rate: Interest rate as decimal (e.g., 0.05 for 5%)

        Raises:
            ValidationError: If account invalid, not savings, or rate invalid
        """
        account = self._get_account(account_id)
        self.validator.account_exists(self.accounts, account_id)
        self.validator.account_not_closed(account)
        self.validator.is_savings_account(account)
        self.validator.is_positive_rate(rate)

        interest_amount = Validation.round_currency(account.balance * rate)

        self._update_balance(account, interest_amount)

        self.transaction_manager.record_transaction(
            account_id=account_id,
            transaction_type='interest',
            amount=interest_amount,
            details={'rate': rate, 'type': 'simple_interest'},
        )

        self._reset_daily_withdrawals_if_needed(account)

    def statement(self, account_id: str) -> Dict:
        """Generate daily statement for an account.

        Args:
            account_id: Account identifier

        Returns:
            Statement dictionary with opening balance, closing balance, and daily transactions

        Raises:
            ValidationError: If account doesn't exist or is closed
        """
        self.validator.account_exists(self.accounts, account_id)
        account = self._get_account(account_id)
        self.validator.account_not_closed(account)

        today = datetime.datetime.now().strftime('%Y-%m-%d')
        transactions = self.transaction_manager.get_transactions_today(account_id)

        return {
            'opening': Validation.round_currency(account.balance - sum(t['amount'] for t in transactions)),
            'closing': Validation.round_currency(account.balance),
            'transactions': transactions,
        }

    def close_account(self, account_id: str) -> None:
        """Close an account (balance must be 0, no today's transactions).

        Args:
            account_id: Account identifier

        Raises:
            ValidationError: If account invalid, balance not 0, or has today's transactions
        """
        self.validator.account_exists(self.accounts, account_id)
        account = self._get_account(account_id)
        self.validator.account_not_closed(account)
        self.validator.is_zero_balance(account)
        self.validator.has_no_today_transactions(account)

        account.is_closed = True

        self.transaction_manager.record_transaction(
            account_id=account_id,
            transaction_type='close',
            amount=0.0,
            details={'action': 'account_closure'},
        )

    def total_assets(self) -> float:
        """Calculate total balance across all accounts.

        Returns:
            Sum of all account balances
        """
        total = 0.0
        for account in self.accounts.values():
            total += account.balance
        return Validation.round_currency(total)

    def get_next_account_id(self) -> str:
        """Get the next sequential account ID."""
        timestamp = datetime.datetime.now()
        return Validation.generate_account_id(timestamp, self.account_sequence)

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> None:
        """Update daily withdrawal limit for an account.

        Args:
            account_id: Account identifier
            limit: New daily withdrawal limit

        Raises:
            ValidationError: If account invalid, limit invalid, or cannot reduce below withdrawals
        """
        self.validator.account_exists(self.accounts, account_id)
        account = self._get_account(account_id)
        self.validator.account_not_closed(account)
        self.validator.is_positive_limit(limit)
        self.validator.can_reduce_daily_limit(account, limit)

        old_limit = account.daily_withdraw_limit
        account.daily_withdraw_limit = float(limit)

        if limit < old_limit:
            today = datetime.datetime.now().strftime('%Y-%m-%d')
            account.daily_withdrawals[today] = 0.0

    def _get_account(self, account_id: str) -> Account:
        """Get account object by ID.

        Args:
            account_id: Account identifier

        Returns:
            Account object
        """
        return self.accounts.get(account_id)

    def _update_balance(self, account: Account, amount: float):
        """Update account balance."""
        account.update_balance(amount)

    def _reset_daily_withdrawals_if_needed(self, account: Account):
        """Reset daily withdrawals when day changes."""
        if account.should_reset_daily_limit():
            account.reset_daily_withdrawals()