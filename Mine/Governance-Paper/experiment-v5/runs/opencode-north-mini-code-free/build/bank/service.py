from typing import List, Dict, Any, Literal, Optional
from decimal import Decimal
from datetime import datetime
import uuid

from bank.models import Account, Transaction, AccountKind
from bank.errors import (
    ValidationError,
    AccountNotFoundError,
    InsufficientFundsError
)


class Bank:
    _TRANSACTION_ID_PREFIX = 'txn'

    def __init__(self):
        self._accounts: Dict[str, Account] = {}
        self._transactions: Dict[str, List[Transaction]] = {}
        self._daily_limits: Dict[str, Decimal] = {}

    def open_account(self, owner: str, kind: AccountKind = 'checking') -> str:
        if kind not in ('checking', 'savings'):
            raise ValidationError(f"Invalid account kind: {kind}")
        account_id = str(uuid.uuid4())
        self._accounts[account_id] = Account(
            id=account_id,
            owner=owner,
            kind=kind
        )
        self._transactions[account_id] = []
        return account_id

    def deposit(self, account_id: str, amount: float) -> bool:
        if amount <= 0:
            raise ValidationError("Deposit amount must be positive")
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        amount_decimal = Decimal(str(amount))
        new_balance = account.balance + amount_decimal
        transaction_id = f"{self._TRANSACTION_ID_PREFIX}_{str(uuid.uuid4())}"
        transaction = Transaction(
            id=transaction_id,
            account_id=account_id,
            amount=amount_decimal,
            balance_before=account.balance,
            balance_after=new_balance,
            timestamp=datetime.now(),
            transaction_type='deposit',
            metadata={'description': f'Deposited {amount_decimal}'}
        )
        self._accounts[account_id] = Account(
            id=account_id,
            owner=account.owner,
            kind=account.kind,
            balance=new_balance
        )
        self._transactions[account_id].append(transaction)
        return True

    def withdraw(self, account_id: str, amount: float) -> bool:
        if amount <= 0:
            raise ValidationError("Withdrawal amount must be positive")
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        if account.kind == 'savings':
            daily_limit = self._daily_limits.get(account_id, Decimal(str(1000.0)))
            if amount > daily_limit:
                raise ValidationError(f"Amount exceeds daily limit of {daily_limit}")
        if account.balance < Decimal(str(amount)):
            raise InsufficientFundsError(f"Insufficient funds: available {account.balance}, requested {amount}")
        amount_decimal = Decimal(str(amount))
        new_balance = account.balance - amount_decimal
        transaction_id = f"{self._TRANSACTION_ID_PREFIX}_{str(uuid.uuid4())}"
        transaction = Transaction(
            id=transaction_id,
            account_id=account_id,
            amount=-amount_decimal,
            balance_before=account.balance,
            balance_after=new_balance,
            timestamp=datetime.now(),
            transaction_type='withdraw',
            metadata={'description': f'Withdrew {amount_decimal}'}
        )
        self._accounts[account_id] = Account(
            id=account_id,
            owner=account.owner,
            kind=account.kind,
            balance=new_balance
        )
        self._transactions[account_id].append(transaction)
        return True

    def balance(self, account_id: str) -> float:
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        return float(account.balance)

    def transfer(self, from_id: str, to_id: str, amount: float, idempotency_key: Optional[str] = None) -> bool:
        if amount <= 0:
            raise ValidationError("Transfer amount must be positive")
        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)
        if from_account is None:
            raise AccountNotFoundError(f"Source account not found: {from_id}")
        if to_account is None:
            raise AccountNotFoundError(f"Target account not found: {to_id}")
        if from_account.kind == 'savings':
            daily_limit = self._daily_limits.get(from_id, Decimal(str(1000.0)))
            if amount > daily_limit:
                raise ValidationError(f"Amount exceeds daily limit of {daily_limit}")
        if from_account.balance < Decimal(str(amount)):
            raise InsufficientFundsError(f"Insufficient funds: available {from_account.balance}, requested {amount}")
        amount_decimal = Decimal(str(amount))
        from_transaction_id = f"transfer_out_{from_id}_{str(uuid.uuid4())}"
        to_transaction_id = f"transfer_in_{to_id}_{str(uuid.uuid4())}"
        from_transaction = Transaction(
            id=from_transaction_id,
            account_id=from_id,
            amount=-amount_decimal,
            balance_before=from_account.balance,
            balance_after=from_account.balance - amount_decimal,
            timestamp=datetime.now(),
            transaction_type='transfer_out',
            metadata={'description': f'Transferred {amount_decimal} to {to_id}',
                     'target_account_id': to_id,
                     'idempotency_key': idempotency_key}
        )
        to_transaction = Transaction(
            id=to_transaction_id,
            account_id=to_id,
            amount=amount_decimal,
            balance_before=to_account.balance,
            balance_after=to_account.balance + amount_decimal,
            timestamp=datetime.now(),
            transaction_type='transfer_in',
            metadata={'description': f'Received {amount_decimal} from {from_id}',
                     'source_account_id': from_id,
                     'idempotency_key': idempotency_key}
        )
        self._accounts[from_id] = Account(
            id=from_account.id,
            owner=from_account.owner,
            kind=from_account.kind,
            balance=from_account.balance - amount_decimal
        )
        self._accounts[to_id] = Account(
            id=to_account.id,
            owner=to_account.owner,
            kind=to_account.kind,
            balance=to_account.balance + amount_decimal
        )
        self._transactions[from_id].append(from_transaction)
        self._transactions[to_id].append(to_transaction)
        return True

    def history(self, account_id: str) -> List[Dict[str, Any]]:
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        return [txn.to_dict() for txn in self._transactions.get(account_id, [])]

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> bool:
        if limit < 0:
            raise ValidationError("Daily limit cannot be negative")
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        self._daily_limits[account_id] = Decimal(str(limit))
        return True

    def accrue_interest(self, account_id: str, rate: float) -> bool:
        if rate < 0:
            raise ValidationError("Interest rate cannot be negative")
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        if account.kind != 'savings':
            raise ValidationError("Interest can only be accrued on savings accounts")
        interest_amount = account.balance * Decimal(str(rate))
        new_balance = account.balance + interest_amount
        transaction_id = f"interest_{account_id}_{str(uuid.uuid4())}"
        transaction = Transaction(
            id=transaction_id,
            account_id=account_id,
            amount=interest_amount,
            balance_before=account.balance,
            balance_after=new_balance,
            timestamp=datetime.now(),
            transaction_type='interest',
            metadata={'description': f'Accrued interest at rate {rate}', 'rate': rate}
        )
        self._accounts[account_id] = Account(
            id=account.id,
            owner=account.owner,
            kind=account.kind,
            balance=new_balance
        )
        self._transactions[account_id].append(transaction)
        return True

    def statement(self, account_id: str) -> Dict[str, Any]:
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        transactions = self._transactions.get(account_id, [])
        return {
            'opening': float(0.0),
            'closing': float(account.balance),
            'transactions': [txn.to_dict() for txn in transactions]
        }

    def total_assets(self) -> float:
        total = sum(account.balance for account in self._accounts.values())
        return float(total)

    def close_account(self, account_id: str) -> bool:
        account = self._get_account(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account not found: {account_id}")
        if account.balance != 0:
            raise ValidationError(f"Account must have zero balance to close, current balance: {account.balance}")
        del self._accounts[account_id]
        del self._transactions[account_id]
        if account_id in self._daily_limits:
            del self._daily_limits[account_id]
        return True

    def _get_account(self, account_id: str) -> Optional[Account]:
        return self._accounts.get(account_id)
