"""
Main implementation of the Bank class.

Provides the complete public API for the in-memory multi-account banking service.
"""

from typing import List, Dict, Optional
from bank.core import AccountKind, TransactionType
from bank.exceptions import *
from bank.validations import *
from bank.persistence import InMemoryDatabase
from bank.services import BankingService
from bank.auditing import TransactionFactory
from bank.constants import MIN_BALANCE_PRECISION
from bank.core import Account


class Bank:
    """
    In-memory multi-account banking service.

    Provides a real financial system with correctness, validation, limits, interest,
    statements, and a complete audit trail.
    """

    def __init__(self):
        self._database = InMemoryDatabase()
        self._service = BankingService(self._database)

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        """
        Open a new account.

        Args:
            owner: Account owner's name.
            kind: Account type, either 'checking' or 'savings'.

        Returns:
            The unique account ID.

        Raises:
            ValueError: If kind is not 'checking' or 'savings'.
        """
        validate_kind(kind)

        kind_enum = AccountKind(kind)
        account_id = self._service.generate_account_id()

        account = Account(
            id=account_id,
            owner=owner,
            kind=kind_enum,
        )

        self._database.update_account(account_id, account.__dict__)

        return account_id

    def deposit(self, account_id: str, amount: float) -> None:
        """
        Deposit funds into an account.

        Args:
            account_id: The account identifier.
            amount: Positive amount to deposit.

        Raises:
            ValueError: If account doesn't exist, amount is not positive, or amount is zero.
        """
        validate_positive_amount(amount, account_id, "deposit amount")

        self._service.validate_account_exists(account_id)

        transaction_id = self._service.generate_transaction_id()
        transaction = TransactionFactory.create_deposit_transaction(
            transaction_id=transaction_id,
            account_id=account_id,
            amount=amount,
        )

        account = self._database.get_account(account_id)
        if account.is_closed:
            raise AccountClosedError(
                f"Cannot deposit to a closed account {account_id}", account_id
            )

        transaction = self._service.execute_transaction(transaction)

    def withdraw(self, account_id: str, amount: float) -> None:
        """
        Withdraw funds from an account.

        Args:
            account_id: The account identifier.
            amount: Positive amount to withdraw.

        Raises:
            ValueError: If account doesn't exist, is closed, has insufficient funds,
                       or amount exceeds daily limit.
        """
        validate_positive_amount(amount, account_id, "withdrawal amount")

        self._service.validate_account_exists(account_id)
        self._service.validate_account_not_closed_for_operation(
            account_id, "withdraw"
        )

        account = self._database.get_account(account_id)

        if account.balance < amount - MIN_BALANCE_PRECISION:
            raise InsufficientFundsError(
                f"Insufficient funds. Balance: {account.balance:.2f}, amount: {amount:.2f}",
                account_id,
                account.balance,
                amount,
            )

        current_daily = account.daily_withdrawn_today
        limit = account.daily_limit

        if current_daily + amount > limit + MIN_BALANCE_PRECISION:
            raise LimitExceededError(
                f"Daily limit exceeded. Current daily: {current_daily:.2f}, amount: {amount:.2f}, limit: {limit:.2f}",
                account_id,
                current_daily,
                amount,
                limit,
            )

        transaction_id = self._service.generate_transaction_id()
        transaction = TransactionFactory.create_withdraw_transaction(
            transaction_id=transaction_id,
            account_id=account_id,
            amount=amount,
        )

        transaction = self._service.execute_transaction(transaction)

    def balance(self, account_id: str) -> float:
        """
        Get the current balance of an account.

        Args:
            account_id: The account identifier.

        Returns:
            The current balance as a float.

        Raises:
            ValueError: If account doesn't exist.
        """
        self._service.validate_account_exists(account_id)

        return self._database.get_account_balance(account_id)

    def transfer(
        self, from_id: str, to_id: str, amount: float, idempotency_key: Optional[str] = None
    ) -> None:
        """
        Transfer funds between accounts.

        Args:
            from_id: Source account identifier.
            to_id: Destination account identifier.
            amount: Positive amount to transfer.
            idempotency_key: Optional idempotency key for duplicate prevention.

        Raises:
            ValueError: If accounts don't exist, from_id == to_id, sender has insufficient
                       funds, or idempotency_key is reused.
        """
        validate_positive_amount(amount, from_id, "transfer amount")

        self._service.validate_account_exists(from_id)
        self._service.validate_account_exists(to_id, "destination account")

        if from_id == to_id:
            raise InvalidAccountError(
                f"Source and destination accounts must be different", from_id, "account_id", from_id
            )

        validate_idempotency_key(idempotency_key, self._database)

        from_account = self._database.get_account(from_id)
        to_account = self._database.get_account(to_id)

        self._service.validate_account_not_closed_for_operation(
            from_id, "transfer"
        )
        self._service.validate_account_not_closed_for_operation(to_id, "transfer")

        if from_account.balance < amount - MIN_BALANCE_PRECISION:
            raise InsufficientFundsError(
                f"Insufficient funds for transfer. Balance: {from_account.balance:.2f}, amount: {amount:.2f}",
                from_id,
                from_account.balance,
                amount,
            )

        current_daily = from_account.daily_withdrawn_today
        limit = from_account.daily_limit

        if current_daily + amount > limit + MIN_BALANCE_PRECISION:
            raise LimitExceededError(
                f"Daily limit exceeded for transfer. Current daily: {current_daily:.2f}, amount: {amount:.2f}, limit: {limit:.2f}",
                from_id,
                current_daily,
                amount,
                limit,
            )

        withdraw_transaction = TransactionFactory.create_withdraw_transaction(
            transaction_id=self._service.generate_transaction_id(),
            account_id=from_id,
            amount=amount,
            reference_id=idempotency_key,
        )

        deposit_transaction = TransactionFactory.create_transfer_in_transaction(
            transaction_id=self._service.generate_transaction_id(),
            account_id=to_id,
            amount=amount,
            from_account_id=from_id,
        )

        deposit_transaction.reference_id = idempotency_key

        self._service.execute_transaction(withdraw_transaction)
        self._service.execute_transaction(deposit_transaction)

    def history(self, account_id: str) -> List[Dict]:
        """
        Get transaction history for an account.

        Args:
            account_id: The account identifier.

        Returns:
            A list of all transaction records for the account.

        Raises:
            ValueError: If account doesn't exist.
        """
        self._service.validate_account_exists(account_id)

        transactions = self._database.get_transaction_history(account_id)
        return [tx.to_dict() for tx in transactions]

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> None:
        """
        Set the daily withdrawal limit for an account.

        Args:
            account_id: The account identifier.
            limit: New daily withdrawal limit (must be positive).

        Raises:
            ValueError: If account doesn't exist or limit is not positive.
        """
        validate_positive_amount(limit, account_id, "daily limit")

        self._service.validate_account_exists(account_id)

        account = self._database.get_account(account_id)
        self._database.update_account(account_id, {"daily_withdrawn_today": 0.0})

    def accrue_interest(self, account_id: str, rate: float) -> None:
        """
        Apply interest to a savings account.

        Args:
            account_id: The account identifier.
            rate: Interest rate (must be between 0 and 1, not 0).

        Raises:
            ValueError: If account doesn't exist, is not savings, rate is invalid,
                       or rate is zero.
        """
        validate_rate(rate, account_id)

        self._service.validate_account_exists(account_id)
        self._service.validate_account_kind(
            account_id, AccountKind.SAVINGS
        )
        self._service.validate_account_not_closed_for_operation(
            account_id, "accrue interest"
        )

        account = self._database.get_account(account_id)
        interest = account.balance * rate

        transaction_id = self._service.generate_transaction_id()
        transaction = TransactionFactory.create_interest_transaction(
            transaction_id=transaction_id,
            account_id=account_id,
            amount=interest,
            rate=rate,
        )

        transaction = self._service.execute_transaction(transaction)

    def statement(self, account_id: str) -> Dict:
        """
        Get a statement for an account.

        Args:
            account_id: The account identifier.

        Returns:
            A dict with keys 'opening', 'closing', 'transactions'.

        Raises:
            ValueError: If account doesn't exist.
        """
        self._service.validate_account_exists(account_id)

        account = self._database.get_account(account_id)

        transactions = self._database.get_transaction_history(account_id)
        sorted_transactions = sorted(
            [tx.to_dict() for tx in transactions],
            key=lambda tx: tx["timestamp"],
        )

        opening_balance = 0.0
        if sorted_transactions:
            opening_balance = sorted_transactions[0]["amount"]
            if sorted_transactions[0]["type"] == TransactionType.WITHDRAW.value:
                opening_balance = -opening_balance
            elif sorted_transactions[0]["type"] == TransactionType.TRANSFER_OUT.value:
                opening_balance = -opening_balance

        return {
            "opening": round(opening_balance, 2),
            "closing": round(account.balance, 2),
            "transactions": sorted_transactions,
        }

    def total_assets(self) -> float:
        """
        Get the total assets across all accounts.

        Returns:
            The sum of all account balances.
        """
        return self._service.get_total_assets()

    def close_account(self, account_id: str) -> None:
        """
        Close an account.

        Args:
            account_id: The account identifier.

        Raises:
            ValueError: If account doesn't exist, is already closed, or balance is not exactly 0.
        """
        self._service.validate_account_exists(account_id)

        account = self._database.get_account(account_id)

        if account.is_closed:
            raise AccountClosedError(
                f"Account {account_id} is already closed", account_id
            )

        if abs(account.balance) >= MIN_BALANCE_PRECISION:
            raise InvalidAccountError(
                f"Account {account_id} has non-zero balance: {account.balance:.2f}. Balance must be exactly 0 to close.",
                account_id,
                "balance",
                account.balance,
            )

        transaction_id = self._service.generate_transaction_id()
        transaction = TransactionFactory.create_close_transaction(
            transaction_id=transaction_id,
            account_id=account_id,
            closing_balance=account.balance,
        )

        self._service.execute_transaction(transaction)
        self._database.close_account(account_id)

    def clear_all_accounts(self) -> None:
        """
        Clear all accounts and transactions.

        This is primarily for testing purposes.
        """
        self._database.clear_all()
