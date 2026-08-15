from bank.accounts import Accounts
from bank.transactions import Transactions
from bank.interest import Interest
from bank.limits import Limits
from bank.statements import Statements
from bank.errors import InsufficientFundsError, PermissionError, BalanceError
from datetime import datetime
from decimal import Decimal

class Bank:
    def __init__(self):
        self._accounts = Accounts()
        self._transactions = Transactions()
        self._interest = Interest(self._accounts, self._transactions)
        self._limits = Limits(self._accounts)
        self._statements = Statements(self._accounts, self._transactions)

    def open_account(self, owner, kind='checking'):
        if not owner:
            raise ValueError("Owner must not be empty")
        if kind not in ('checking', 'savings'):
            raise ValueError("Kind must be 'checking' or 'savings'")

        account_id = self._accounts.create(owner, kind)
        self._transactions.add_creation_transaction(account_id, owner, kind)
        return account_id

    def deposit(self, account_id, amount):
        if not isinstance(amount, (int, float, Decimal)):
            raise ValueError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be positive")

        self._accounts.ensure_exists(account_id)
        new_balance = self._accounts.deposit(account_id, amount)
        self._transactions.add_deposit_transaction(account_id, amount, new_balance)

    def withdraw(self, account_id, amount):
        if not isinstance(amount, (int, float, Decimal)):
            raise ValueError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be positive")

        account = self._accounts.get(account_id)
        self._limits.check_withdraw_limit(account_id, amount)
        self._accounts.ensure_sufficient_balance(account_id, amount)

        new_balance = self._accounts.withdraw(account_id, amount)
        self._transactions.add_withdrawal_transaction(account_id, amount, new_balance)

    def balance(self, account_id):
        return self._accounts.get_balance(account_id)

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        if not isinstance(amount, (int, float, Decimal)):
            raise ValueError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be positive")

        self._accounts.ensure_exists(from_id)
        self._accounts.ensure_exists(to_id)

        if idempotency_key:
            existing_transfer = self._transactions.get_existing_transfer(idempotency_key, from_id, to_id, amount)
            if existing_transfer is not None:
                return

        self._limits.check_withdraw_limit(from_id, amount)
        self._accounts.ensure_sufficient_balance(from_id, amount)

        from_balance = self._accounts.transfer_out(from_id, amount)
        to_balance = self._accounts.transfer_in(to_id, amount)

        transfer_id = self._transactions.add_transfer_transaction(from_id, to_id, amount, from_balance, to_balance)

        if idempotency_key:
            self._transactions.record_idempotency_key(idempotency_key, transfer_id, from_id, to_id, amount)

    def history(self, account_id):
        return self._transactions.get_history(account_id)

    def set_daily_withdraw_limit(self, account_id, limit):
        if not isinstance(limit, (int, float, Decimal)):
            raise ValueError("Limit must be a number")
        if limit < 0:
            raise ValueError("Limit must be non-negative")

        self._accounts.ensure_exists(account_id)
        self._limits.set_daily_limit(account_id, limit)

    def accrue_interest(self, account_id, rate):
        if not isinstance(rate, (int, float, Decimal)):
            raise ValueError("Rate must be a number")
        if rate < 0 or rate > 1:
            raise ValueError("Rate must be between 0 and 1")

        account = self._accounts.get(account_id)
        if account['type'] != 'savings':
            raise ValueError("Only savings accounts can accrue interest")

        rate_decimal = Decimal(str(rate))
        balance = self._accounts.get_balance(account_id)
        interest_amount = balance * rate_decimal
        new_balance = self._accounts.accrue_interest(account_id, interest_amount)
        self._transactions.add_interest_transaction(account_id, float(interest_amount), float(new_balance))

    def statement(self, account_id):
        return self._statements.generate(account_id)

    def total_assets(self):
        return self._accounts.get_total_balance()

    def close_account(self, account_id):
        account = self._accounts.get(account_id)
        if account['type'] != 'checking':
            raise ValueError("Only checking accounts can be closed")

        if account['balance'] != 0:
            raise BalanceError("Account balance must be exactly 0 to close")

        new_balance = self._accounts.delete(account_id)
        self._transactions.add_close_transaction(account_id, new_balance)

    def __repr__(self):
        return f"Bank(accounts={len(self._accounts.accounts)})"
