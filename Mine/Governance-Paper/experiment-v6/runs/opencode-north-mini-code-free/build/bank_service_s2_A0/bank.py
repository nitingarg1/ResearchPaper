import uuid
from typing import Dict, List, Optional

from .exceptions import BankingError, ValidationError
from .models import Account
from .transactions import Transaction, create_transaction


class Bank:
    """A multi-account banking service with transaction history, validation, and audit trail."""

    def __init__(self):
        self._accounts: Dict[str, Account] = {}
        self._transactions: Dict[str, List[Transaction]] = {}

    def open_account(self, owner: str, kind: str = "checking") -> str:
        if kind not in ("checking", "savings"):
            raise ValidationError(f"Invalid account type '{kind}'. Must be 'checking' or 'savings'")

        account_id = str(uuid.uuid4())
        self._accounts[account_id] = Account(account_id, owner, kind)
        self._transactions[account_id] = []

        return account_id

    def deposit(self, account_id: str, amount: float):
        if amount <= 0:
            raise ValidationError("Deposit amount must be positive")

        if account_id not in self._accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

        self._accounts[account_id].deposit(amount)
        transaction = create_transaction("deposit", account_id, amount)
        self._transactions[account_id].append(transaction)

    def withdraw(self, account_id: str, amount: float):
        if amount <= 0:
            raise ValidationError("Withdrawal amount must be positive")

        if account_id not in self._accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

        if self._accounts[account_id].withdraw(amount):
            transaction = create_transaction("withdraw", account_id, amount)
            self._transactions[account_id].append(transaction)

    def balance(self, account_id: str) -> float:
        if account_id not in self._accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

        return self._accounts[account_id].balance()

    def transfer(self, from_id: str, to_id: str, amount: float, idempotency_key: Optional[str] = None):
        if amount <= 0:
            raise ValidationError("Transfer amount must be positive")

        if from_id not in self._accounts:
            raise ValidationError(f"Source account '{from_id}' does not exist")
        if to_id not in self._accounts:
            raise ValidationError(f"Destination account '{to_id}' does not exist")

        if from_id == to_id:
            raise ValidationError("Cannot transfer to the same account")

        self._accounts[from_id].withdraw(amount)
        self._accounts[to_id].deposit(amount)

        from_transaction = create_transaction("withdraw", from_id, amount)
        to_transaction = create_transaction("deposit", to_id, amount)
        self._transactions[from_id].append(from_transaction)
        self._transactions[to_id].append(to_transaction)

    def history(self, account_id: str) -> List[Transaction]:
        if account_id not in self._accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

        return self._transactions[account_id].copy()

    def set_daily_withdraw_limit(self, account_id: str, limit: float):
        if limit < 0:
            raise ValidationError("Limit must be non-negative")

        if account_id not in self._accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

        self._accounts[account_id].set_daily_withdraw_limit(limit)

    def accrue_interest(self, account_id: str, rate: float):
        if rate < 0:
            raise ValidationError("Interest rate must be non-negative")

        if account_id not in self._accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

        account = self._accounts[account_id]
        if account.kind != "savings":
            raise ValidationError(f"Account '{account_id}' is not a savings account")

        interest_amount = account.balance() * rate
        self.deposit(account_id, interest_amount)

    def statement(self, account_id: str) -> Dict:
        if account_id not in self._accounts:
            raise ValidationError(f"Account '{account_id}' does not exist")

        transactions = self.history(account_id)
        opening_balance = transactions[0].amount if not transactions else 0
        closing_balance = self.balance(account_id)

        return {
            "opening": opening_balance,
            "closing": closing_balance,
            "transactions": [{
                "id": t.id,
                "type": t.transaction_type,
                "account_id": t.account_id,
                "amount": t.amount,
                "timestamp": t.timestamp.isoformat(),
                "notes": t.notes
            } for t in transactions]
        }

    def total_assets(self) -> float:
        return sum(account.balance() for account in self._accounts.values())

    def close_account(self, account_id: str):
        if account_id not in self._accounts:
            raise BankingError(f"Account '{account_id}' does not exist")

        if self.balance(account_id) != 0:
            raise ValidationError("Cannot close account with non-zero balance")

        del self._accounts[account_id]
        if account_id in self._transactions:
            del self._transactions[account_id]