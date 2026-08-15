from typing import Dict, List, Optional
from datetime import datetime

from .exceptions import BankError, InsufficientFundsError, InvalidAccountError
from .models import Account, AccountType, Transaction, TransactionRecord
from .validators import AccountValidator
from .services import InterestService

class Bank:
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.accounts_by_owner: Dict[str, str] = {}
        self.closed_account_ids: List[str] = []

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        account_type = AccountType(kind.lower())
        account = Account(account_type, owner)
        account_id = account.account_id
        self.accounts[account_id] = account
        self.accounts_by_owner[owner] = account_id
        return account_id

    def deposit(self, account_id: str, amount: float) -> None:
        self._validate_active_account(account_id)
        AccountValidator.validate_amount(amount)
        self.accounts[account_id].deposit(amount)

    def withdraw(self, account_id: str, amount: float) -> None:
        self._validate_active_account(account_id)
        account = self.accounts[account_id]
        AccountValidator.validate_amount(amount)
        AccountValidator.validate_daily_withdraw_limit(account, amount)
        account.withdraw(amount)

    def balance(self, account_id: str) -> float:
        self._validate_active_account(account_id)
        return self.accounts[account_id].balance

    def transfer(self, from_id: str, to_id: str, amount: float, idempotency_key: Optional[str] = None) -> None:
        self._validate_active_account(from_id)
        self._validate_active_account(to_id)
        AccountValidator.validate_amount(amount)

        from_account = self.accounts[from_id]
        to_account = self.accounts[to_id]

        from_account.withdraw(amount)
        to_account.deposit(amount)

    def history(self, account_id: str) -> List[TransactionRecord]:
        self._validate_active_account(account_id)
        return self.accounts[account_id].get_history()

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> None:
        self._validate_active_account(account_id)
        AccountValidator.validate_amount(limit)
        self.accounts[account_id].withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate: float) -> None:
        self._validate_active_account(account_id)
        account = self.accounts[account_id]
        
        if account.account_type != AccountType.SAVINGS:
            raise InvalidAccountError(f"Interest accrual only allowed for savings accounts")

        InterestService.accrue(account, rate)

    def statement(self, account_id: str) -> Dict[str, object]:
        self._validate_active_account(account_id)
        account = self.accounts[account_id]
        
        return {
            'opening': account.opening_balance,
            'closing': account.balance,
            'transactions': account.get_history()
        }

    def total_assets(self) -> float:
        return sum(account.balance for account in self.accounts.values())

    def close_account(self, account_id: str) -> None:
        if account_id not in self.accounts:
            raise InvalidAccountError(f"Account not found")
        
        account = self.accounts[account_id]
        if account.balance != 0:
            raise BankError(f"Cannot close account with balance: {account.balance}")
        
        self.closed_account_ids.append(account_id)
        del self.accounts[account_id]
        del self.accounts_by_owner[account.account_owner]

    def _validate_active_account(self, account_id: str) -> None:
        if account_id not in self.accounts or account_id in self.closed_account_ids:
            raise InvalidAccountError(f"Account not found or closed")