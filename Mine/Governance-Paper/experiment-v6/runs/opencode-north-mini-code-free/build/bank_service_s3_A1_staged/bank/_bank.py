from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Union
from uuid import UUID, uuid4
import threading

from bank._account import Account
from bank._transaction import Transaction
from bank._exceptions import (
    AccountNotFoundError,
    AccountAlreadyClosedError,
    InvalidAccountTypeError,
    InsufficientFundsError,
    DailyLimitExceededError,
    InvalidTransactionError,
    InvalidInputError,
    SystemConstraintError,
)


class Bank:
    def __init__(self):
        self.accounts: Dict[UUID, Account] = {}
        self.transactions: Dict[UUID, Transaction] = {}
        self.next_transaction_id: int = 1
        self._system_lock = threading.Lock()

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        """Open a new bank account.
        
        Args:
            owner: Account owner's name
            kind: Account type - 'checking' or 'savings'
        
        Returns:
            str: New account ID
        
        Raises:
            ValueError: If owner is empty or invalid, or kind is invalid
        """
        if not self._validate_owner(owner):
            raise InvalidInputError(f"Owner must be non-empty string (1-100 characters)")
        
        if not self._validate_kind(kind):
            raise InvalidInputError(f"Kind must be either 'checking' or 'savings'")
        
        account_id = uuid4()
        
        if kind == 'checking':
            withdraw_limit = Decimal("5000.00")
        else:
            withdraw_limit = Decimal("10000.00")
        
        account = Account(
            account_id=account_id,
            owner=owner,
            kind=kind,
            withdraw_limit=withdraw_limit
        )
        
        with self._system_lock:
            self.accounts[account_id] = account
        
        return str(account_id)

    def deposit(self, account_id: str, amount: Union[int, float, Decimal]) -> str:
        """Deposit funds into an account.
        
        Args:
            account_id: Target account ID
            amount: Amount to deposit (must be positive)
        
        Returns:
            str: Transaction ID of the deposit
        
        Raises:
            ValueError: If account doesn't exist or amount is invalid
        """
        try:
            account_id_uuid = UUID(account_id)
        except ValueError:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        
        if account_id_uuid not in self.accounts:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        
        amount_decimal = self._validate_amount(amount)
        
        if amount_decimal <= 0:
            raise InvalidTransactionError(f"Deposit amount must be positive (minimum $0.01)")
        
        if amount_decimal > Decimal("1000000.00"):
            raise InvalidTransactionError(f"Deposit amount exceeds maximum of $1,000,000.00")
        
        transaction_id = str(uuid4())
        transaction_id_uuid = uuid4()
        
        transaction = Transaction(
            transaction_id=transaction_id_uuid,
            timestamp=datetime.now(),
            type="deposit",
            amount=amount_decimal,
            from_account_id=None,
            to_account_id=account_id_uuid,
            status="completed",
            metadata={}
        )
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            self.accounts[account_id_uuid].balance += amount_decimal
            self.accounts[account_id_uuid].history.append(transaction)
            self.transactions[transaction_id_uuid] = transaction
        
        return transaction_id

    def withdraw(self, account_id: str, amount: Union[int, float, Decimal]) -> str:
        """Withdraw funds from an account.
        
        Args:
            account_id: Source account ID
            amount: Amount to withdraw (must be positive)
        
        Returns:
            str: Transaction ID of the withdrawal
        
        Raises:
            ValueError: If account doesn't exist, amount is invalid, or insufficient funds/daily limit
        """
        try:
            account_id_uuid = UUID(account_id)
        except ValueError:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        
        if account_id_uuid not in self.accounts:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        
        amount_decimal = self._validate_amount(amount)
        
        if amount_decimal <= 0:
            raise InvalidTransactionError(f"Withdrawal amount must be positive (minimum $0.01)")
        
        today = date.today()
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            account = self.accounts[account_id_uuid]
            
            if account.closed:
                raise AccountAlreadyClosedError(f"Account is closed: {account_id}")
            
            if amount_decimal > account.balance:
                raise InsufficientFundsError(
                    f"Account {account_id} has {account.balance:.2f}, needs {amount_decimal:.2f}"
                )
            
            if not account.can_withdraw(amount_decimal, today):
                if account.withdraw_used + amount_decimal > account.withdraw_limit:
                    raise DailyLimitExceededError(
                        f"Daily limit exceeded: {account.withdraw_used:.2f} > {account.withdraw_limit:.2f}"
                    )
            
            transaction_id = str(uuid4())
            transaction_id_uuid = uuid4()
            
            transaction = Transaction(
                transaction_id=transaction_id_uuid,
                timestamp=datetime.now(),
                type="withdraw",
                amount=-amount_decimal,
                from_account_id=account_id_uuid,
                to_account_id=None,
                status="completed",
                metadata={}
            )
            
            account.balance -= amount_decimal
            account.withdraw_used += amount_decimal
            account.history.append(transaction)
            self.transactions[transaction_id_uuid] = transaction
        
        return transaction_id

    def balance(self, account_id: str) -> Decimal:
        """Get current account balance.
        
        Args:
            account_id: Account ID
        
        Returns:
            Decimal: Current account balance
        
        Raises:
            ValueError: If account doesn't exist
        """
        try:
            account_id_uuid = UUID(account_id)
        except ValueError:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            return self.accounts[account_id_uuid].balance

    def transfer(self, from_id: str, to_id: str, amount: Union[int, float, Decimal], idempotency_key: Optional[str] = None) -> str:
        """Transfer funds between accounts.
        
        Args:
            from_id: Source account ID
            to_id: Target account ID
            amount: Amount to transfer (must be positive)
            idempotency_key: Optional user-provided key for deduplication
        
        Returns:
            str: Transaction ID of the transfer
        
        Raises:
            ValueError: If accounts don't exist, amount is invalid, or transfer is not allowed
        """
        try:
            from_id_uuid = UUID(from_id)
        except ValueError:
            raise AccountNotFoundError(f"Account not found: {from_id}")
        
        try:
            to_id_uuid = UUID(to_id)
        except ValueError:
            raise AccountNotFoundError(f"Account not found: {to_id}")
        
        if from_id_uuid not in self.accounts:
            raise AccountNotFoundError(f"Account not found: {from_id}")
        
        if to_id_uuid not in self.accounts:
            raise AccountNotFoundError(f"Account not found: {to_id}")
        
        if from_id == to_id:
            raise InvalidTransactionError(f"Cannot transfer to/from self")
        
        amount_decimal = self._validate_amount(amount)
        
        if amount_decimal <= 0:
            raise InvalidTransactionError(f"Transfer amount must be positive (minimum $0.01)")
        
        today = date.today()
        
        with self._system_lock:
            if from_id_uuid not in self.accounts or to_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {from_id}")
            
            from_account = self.accounts[from_id_uuid]
            to_account = self.accounts[to_id_uuid]
            
            if from_account.closed:
                raise AccountAlreadyClosedError(f"Source account is closed: {from_id}")
            
            if to_account.closed:
                raise AccountAlreadyClosedError(f"Target account is closed: {to_id}")
            
            if amount_decimal > from_account.balance:
                raise InsufficientFundsError(
                    f"Account {from_id} has {from_account.balance:.2f}, needs {amount_decimal:.2f}"
                )
            
            if idempotency_key and self._find_existing_transaction(idempotency_key):
                existing_transaction = self._find_existing_transaction(idempotency_key)
                
                if existing_transaction.status != "completed":
                    raise InvalidTransactionError(f"Transaction with idempotency key '{idempotency_key}' is not completed")
                
                return str(existing_transaction.id)
            
            transaction_id = str(uuid4())
            transaction_id_uuid = uuid4()
            
            from_transaction = Transaction(
                transaction_id=transaction_id_uuid,
                timestamp=datetime.now(),
                type="transfer_out",
                amount=-amount_decimal,
                from_account_id=from_id_uuid,
                to_account_id=to_id_uuid,
                status="completed",
                idempotency_key=idempotency_key,
                metadata={}
            )
            
            to_transaction = Transaction(
                transaction_id=uuid4(),
                timestamp=datetime.now(),
                type="transfer_in",
                amount=amount_decimal,
                from_account_id=from_id_uuid,
                to_account_id=to_id_uuid,
                status="completed",
                idempotency_key=idempotency_key,
                metadata={}
            )
            
            from_account.balance -= amount_decimal
            from_account.withdraw_used += amount_decimal
            from_account.history.append(from_transaction)
            
            to_account.balance += amount_decimal
            to_account.history.append(to_transaction)
            
            self.transactions[transaction_id_uuid] = from_transaction
            self.transactions[to_transaction.id] = to_transaction
        
        return transaction_id

    def history(self, account_id: str) -> List[Dict]:
        """Get transaction history for an account.
        
        Args:
            account_id: Account ID
        
        Returns:
            List[Dict]: List of transaction records, in order
        
        Raises:
            ValueError: If account doesn't exist
        """
        account_id_uuid = UUID(account_id)
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            account = self.accounts[account_id_uuid]
            
            transaction_records = []
            for transaction in account.history:
                transaction_records.append(self._transaction_to_dict(transaction))
            
            return transaction_records

    def set_daily_withdraw_limit(self, account_id: str, limit: Union[int, float, Decimal]) -> None:
        """Set daily withdrawal limit for an account.
        
        Args:
            account_id: Account ID
            limit: New daily withdrawal limit (must be positive)
        
        Raises:
            ValueError: If account doesn't exist or limit is invalid
        """
        account_id_uuid = UUID(account_id)
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            account = self.accounts[account_id_uuid]
            
            limit_decimal = self._validate_amount(limit)
            
            if limit_decimal <= 100.00:
                raise InvalidTransactionError(f"Limit must be at least $100.00")
            
            if limit_decimal < account.withdraw_used:
                raise InvalidTransactionError(f"Limit cannot be less than current daily withdrawal: {account.withdraw_used:.2f}")
            
            account.withdraw_limit = limit_decimal

    def accrue_interest(self, account_id: str, rate: float) -> str:
        """Accrue interest on savings account.
        
        Args:
            account_id: Account ID
            rate: Interest rate as decimal (e.g., 0.05 for 5%)
        
        Returns:
            str: Transaction ID for the interest accrual
        
        Raises:
            ValueError: If account doesn't exist, is checking, or is closed
        """
        account_id_uuid = UUID(account_id)
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            account = self.accounts[account_id_uuid]
            
            if account.kind != "savings":
                raise InvalidAccountTypeError(f"Only savings accounts can accrue interest: {account_id}")
            
            if account.closed:
                raise AccountAlreadyClosedError(f"Account is closed: {account_id}")
            
            if rate <= 0 or rate > 0.5:
                raise InvalidTransactionError(f"Interest rate must be positive and ≤ 50%: {rate}")
            
            interest = account.balance * Decimal(str(rate))
            
            interest = interest.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            
            transaction_id = str(uuid4())
            transaction_id_uuid = uuid4()
            
            transaction = Transaction(
                transaction_id=transaction_id_uuid,
                timestamp=datetime.now(),
                type="accrue_interest",
                amount=interest,
                from_account_id=None,
                to_account_id=account_id_uuid,
                status="completed",
                metadata={"rate": rate}
            )
            
            account.balance += interest
            account.history.append(transaction)
            self.transactions[transaction_id_uuid] = transaction
        
        return transaction_id

    def statement(self, account_id: str, report_date: Optional[datetime] = None) -> Dict:
        """Generate account statement.
        
        Args:
            account_id: Account ID
            report_date: Optional date for statement (default: current date)
        
        Returns:
            Dict: Statement with 'opening', 'closing', and 'transactions' keys
        
        Raises:
            ValueError: If account doesn't exist
        """
        try:
            account_id_uuid = UUID(account_id)
        except ValueError:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        
        if report_date is None:
            report_date = datetime.now()
        
        today = date.today()
        
        if report_date.date() > today:
            raise InvalidTransactionError(f"Report date cannot be in the future")
        
        from_date = report_date - timedelta(days=365)
        from_date = datetime.combine(from_date.date(), datetime.min.time())
        today_datetime = datetime.combine(today, datetime.min.time())
        
        if from_date.date() < today - timedelta(days=365):
            raise InvalidTransactionError(f"Statement date range cannot exceed 1 year")
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            account = self.accounts[account_id_uuid]
            
            opening_balance = account.balance
            
            transactions_in_range = []
            total_deposits = Decimal("0.00")
            total_withdrawals = Decimal("0.00")
            
            for transaction in account.history:
                if transaction.timestamp.date() >= from_date.date() and transaction.timestamp.date() <= report_date.date():
                    transactions_dict = self._transaction_to_dict(transaction)
                    transactions_in_range.append(transactions_dict)
                    
                    if transaction.type == "deposit":
                        total_deposits += transaction.amount
                    elif transaction.type == "withdraw":
                        total_withdrawals += transaction.amount
                    elif transaction.type == "transfer_in":
                        total_deposits += transaction.amount
                    elif transaction.type == "transfer_out":
                        total_withdrawals += transaction.amount
                    elif transaction.type == "accrue_interest":
                        total_deposits += transaction.amount
            
            closing_balance = opening_balance + total_deposits + total_withdrawals
        
        return {
            "opening": from_date.date().isoformat(),
            "closing": report_date.date().isoformat(),
            "transactions": transactions_in_range,
            "total_deposits": float(total_deposits),
            "total_withdrawals": float(total_withdrawals),
        }

    def total_assets(self) -> Decimal:
        """Get total assets across all accounts.
        
        Returns:
            Decimal: Sum of all account balances
        """
        with self._system_lock:
            total = Decimal("0.00")
            
            for account in self.accounts.values():
                if not account.closed:
                    total += account.balance
            
            return total

    def close_account(self, account_id: str) -> bool:
        """Close an account.
        
        Args:
            account_id: Account ID
        
        Returns:
            bool: True if account was closed
        
        Raises:
            ValueError: If account doesn't exist, is already closed, or has non-zero balance
        """
        try:
            account_id_uuid = UUID(account_id)
        except ValueError:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        
        with self._system_lock:
            if account_id_uuid not in self.accounts:
                raise AccountNotFoundError(f"Account not found: {account_id}")
            
            account = self.accounts[account_id_uuid]
            
            if account.closed:
                raise AccountAlreadyClosedError(f"Account is already closed: {account_id}")
            
            if account.balance != Decimal("0.00"):
                raise InvalidTransactionError(f"Account balance must be exactly $0.00: {account.balance:.2f}")
            
            has_pending = any(t.status == "pending" for t in account.history)
            
            if has_pending:
                raise InvalidTransactionError(f"Account has pending transactions")
            
            account.closed = True
            return True

    def _validate_owner(self, owner: str) -> bool:
        if not owner or not isinstance(owner, str):
            return False
        if len(owner) > 100 or len(owner) < 1:
            return False
        return True

    def _validate_kind(self, kind: str) -> bool:
        return kind in ["checking", "savings"]

    def _validate_amount(self, amount: Union[int, float, Decimal]) -> Decimal:
        if isinstance(amount, int):
            amount = Decimal(str(amount))
        elif isinstance(amount, float):
            amount = Decimal(str(amount))
        
        if amount < Decimal("0.01"):
            raise InvalidTransactionError(f"Amount must be at least $0.01")
        
        if amount > Decimal("1000000.00"):
            raise InvalidTransactionError(f"Amount exceeds maximum of $1,000,000.00")
        
        return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def _find_existing_transaction(self, idempotency_key: str):
        for transaction in self.transactions.values():
            if transaction.idempotency_key == idempotency_key:
                return transaction
        return None

    def _transaction_to_dict(self, transaction: Transaction) -> Dict:
        return {
            "id": str(transaction.id),
            "timestamp": transaction.timestamp.isoformat(),
            "type": transaction.type,
            "amount": float(transaction.amount),
            "from_account_id": str(transaction.from_account_id) if transaction.from_account_id else None,
            "to_account_id": str(transaction.to_account_id) if transaction.to_account_id else None,
            "status": transaction.status,
            "metadata": transaction.metadata,
        }

    def _to_account_dict(self, account: Account) -> Dict:
        return {
            "id": str(account.id),
            "owner": account.owner,
            "kind": account.kind,
            "balance": float(account.balance),
            "withdraw_limit": float(account.withdraw_limit),
            "withdraw_used": float(account.withdraw_used),
            "last_withdraw_day": account.last_withdraw_day,
            "closed": account.closed,
        }
