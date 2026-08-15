"""
Core banking operations implementation according to SPEC.md v2.0
"""

import uuid
from typing import Dict, List, Optional, Tuple
from decimal import Decimal
from datetime import datetime, timezone, date

from .account import Account
from .transaction import Transaction


class Operations:
    """Core banking operations with business rule enforcement"""

    def __init__(self, accounts: Dict, transactions: Dict):
        self.accounts = accounts
        self.transactions = transactions

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        if not isinstance(owner, str):
            raise TypeError("Owner must be a string")

        if not isinstance(kind, str):
            raise TypeError("Kind must be a string")

        kind_lower = kind.lower()
        if kind_lower not in ['checking', 'savings']:
            raise ValueError("Kind must be 'checking' or 'savings'")

        if not owner or not owner.strip():
            raise ValueError("Owner cannot be empty")

        if not owner.replace(' ', '').isalnum():
            raise ValueError("Owner cannot contain special characters")

        account = Account(owner, kind_lower)
        self.accounts[account.id] = account
        return account.id

    def close_account(self, account_id: str) -> None:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise ValueError(f"Account {account_id} is not active")

        if account.balance != Decimal('0'):
            raise ValueError(f"Account {account_id} has non-zero balance")

        if account.daily_withdrawals > 0:
            raise ValueError(f"Account {account_id} has withdrawals today")

        account.close()

    def balance(self, account_id: str) -> float:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise RuntimeError(f"Account {account_id} is closed")

        return float(account.balance)

    def deposit(self, account_id: str, amount: float) -> float:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise RuntimeError(f"Account {account_id} is closed")

        if not isinstance(amount, (int, float)):
            raise TypeError("Amount must be a number")

        amount_decimal = Decimal(str(amount))

        if amount_decimal <= 0:
            raise ValueError("Amount must be positive")

        if amount_decimal > Decimal('100000'):
            raise ValueError("Amount exceeds daily deposit limit of 100000")

        balance_after = account.deposit(float(amount), date.today())
        if balance_after is None:
            raise RuntimeError(f"Account {account_id} cannot accept deposits")

        transaction = Transaction(account_id, 'deposit', float(amount), float(balance_after), {
            'idempotency_key': account_id + '_deposit'
        })
        self.transactions[transaction.id] = transaction

        return float(balance_after)

    def withdraw(self, account_id: str, amount: float) -> float:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise RuntimeError(f"Account {account_id} is closed")

        if not isinstance(amount, (int, float)):
            raise TypeError("Amount must be a number")

        amount_decimal = Decimal(str(amount))

        if amount_decimal <= 0:
            raise ValueError("Amount must be positive")

        if not account.can_withdraw(float(amount)):
            if amount_decimal > account.per_transaction_limit:
                raise ValueError(f"Amount {amount} exceeds per-transaction limit of {float(account.per_transaction_limit)}")
            if account.balance < amount_decimal:
                raise ValueError(f"Insufficient funds")
            if account.daily_withdrawn + amount_decimal > account.daily_limit:
                raise ValueError(f"Amount would exceed daily limit of {float(account.daily_limit)}")
            raise ValueError("Invalid withdrawal")

        balance_after = account.withdraw(float(amount), date.today())
        if balance_after is None:
            raise RuntimeError(f"Account {account_id} cannot withdraw")

        transaction = Transaction(account_id, 'withdraw', float(amount), float(balance_after), {
            'idempotency_key': account_id + '_withdraw'
        })
        self.transactions[transaction.id] = transaction

        return float(balance_after)

    def transfer(self, from_id: str, to_id: str, amount: float, idempotency_key: Optional[str] = None) -> str:
        if from_id not in self.accounts or to_id not in self.accounts:
            raise KeyError(f"One or both accounts not found")

        from_account = self.accounts[from_id]
        to_account = self.accounts[to_id]

        if from_account.status != 'active' or to_account.status != 'active':
            raise RuntimeError("One or both accounts are closed")

        if from_id == to_id:
            raise ValueError("Cannot transfer to same account")

        if not isinstance(amount, (int, float)):
            raise TypeError("Amount must be a number")

        amount_decimal = Decimal(str(amount))

        if amount_decimal <= 0:
            raise ValueError("Amount must be positive")

        if not from_account.can_withdraw(float(amount)):
            raise ValueError("Transfer amount exceeds withdrawal limits")

        if from_account.balance < amount_decimal:
            raise ValueError("Insufficient funds")

        today = date.today()

        from_balance_after = from_account.withdraw(float(amount), today)
        if from_balance_after is None:
            raise RuntimeError(f"From account {from_id} cannot withdraw")

        to_balance_after = to_account.deposit(float(amount), today)
        if to_balance_after is None:
            raise RuntimeError(f"To account {to_id} cannot deposit")

        transfer_tx_id = str(uuid.uuid4())

        if idempotency_key:
            existing_key = next((tx_id for tx_id, tx in self.transactions.items()
                                if tx.metadata.get('idempotency_key') == idempotency_key), None)
            if existing_key:
                raise RuntimeError(f"Duplicate transfer detected with idempotency key: {idempotency_key}")

        from_tx = Transaction(from_id, 'transfer_out', float(amount), float(from_balance_after), {
            'idempotency_key': idempotency_key,
            'transfer_id': transfer_tx_id,
            'to_account': to_id
        })
        self.transactions[from_tx.id] = from_tx

        to_tx = Transaction(to_id, 'transfer_in', float(amount), float(to_balance_after), {
            'idempotency_key': idempotency_key,
            'transfer_id': transfer_tx_id,
            'from_account': from_id
        })
        self.transactions[to_tx.id] = to_tx

        return transfer_tx_id

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> float:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise RuntimeError(f"Account {account_id} is closed")

        if not isinstance(limit, (int, float)):
            raise TypeError("Limit must be a number")

        return account.update_daily_limit(limit)

    def accrue_interest(self, account_id: str, rate: float) -> float:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise RuntimeError(f"Account {account_id} is closed")

        if account.type != 'savings':
            raise ValueError(f"Account {account_id} is not a savings account")

        if not isinstance(rate, (int, float)):
            raise TypeError("Rate must be a number")

        rate_decimal = Decimal(str(rate))

        if rate_decimal < 0:
            raise ValueError("Interest rate cannot be negative")

        if rate_decimal > Decimal('1.0'):
            raise ValueError("Interest rate exceeds maximum of 100%")

        interest_amount = rate_decimal * account.balance

        if account.balance + interest_amount < 0:
            raise RuntimeError("Interest accrual would cause overdraft")

        balance_after = account.deposit(float(interest_amount), date.today())

        transaction = Transaction(account_id, 'interest', float(interest_amount), float(balance_after), {
            'rate': rate,
            'description': f"Interest at {rate * 100}% rate"
        })
        self.transactions[transaction.id] = transaction

        return float(balance_after)

    def history(self, account_id: str) -> List[Dict]:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise ValueError(f"Account {account_id} is not active")

        sorted_transactions = sorted([
            tx for tx in self.transactions.values() if tx.account_id == account_id
        ], key=lambda tx: tx.timestamp)

        return [tx.to_dict() for tx in sorted_transactions]

    def statement(self, account_id: str) -> Dict:
        if account_id not in self.accounts:
            raise KeyError(f"Account not found: {account_id}")

        account = self.accounts[account_id]

        if account.status != 'active':
            raise ValueError(f"Account {account_id} is not active")

        all_account_txs = [
            tx for tx in self.transactions.values() if tx.account_id == account_id
        ]
        all_account_txs.sort(key=lambda tx: tx.timestamp)

        statements = []
        for tx in all_account_txs:
            statements.append({
                'id': tx.id,
                'type': tx.type,
                'amount': tx.amount,
                'timestamp': tx.timestamp.isoformat(),
                'balance_after': tx.balance_after,
                'description': self._get_transaction_description(tx)
            })

        return {
            'opening': {
                'balance': float(account.balance),
                'date': account.created_at.isoformat()
            },
            'closing': {
                'balance': float(account.balance),
                'date': datetime.now(timezone.utc).isoformat()
            },
            'transactions': statements
        }

    def _get_transaction_description(self, tx: Transaction) -> str:
        descriptions = {
            'deposit': 'Cash deposit',
            'withdraw': 'Withdrawal',
            'transfer_in': 'Transfer in',
            'transfer_out': 'Transfer out',
            'interest': f'Interest at {tx.metadata.get("rate", 0) * 100}%'
        }
        return descriptions.get(tx.type, 'Transaction')

    def total_assets(self) -> float:
        total = Decimal('0')

        for account in self.accounts.values():
            if account.status == 'active':
                total += account.balance

        return float(total)
