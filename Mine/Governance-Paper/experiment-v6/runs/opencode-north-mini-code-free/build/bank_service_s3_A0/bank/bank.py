from bank.accounts import Account, AccountKind
from bank.transactions import Transaction, TransactionType
from bank.exceptions import BankingError
from bank.validators import TransactionValidator


class Bank:
    def __init__(self):
        self._accounts = {}
        self._transactions = {}
        self._next_account_id = 1

    def open_account(self, owner, kind='checking'):
        if not owner:
            raise ValueError('Owner cannot be empty')

        kind_enum = AccountKind(kind)
        account = Account(self._next_account_id, owner, kind_enum)
        self._accounts[account.id] = account
        self._next_account_id += 1
        return account.id

    def deposit(self, account_id, amount):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")
        TransactionValidator.validate_deposit_amount(amount)

        account = self._accounts[account_id]
        account.add_transaction(Transaction(TransactionType.DEPOSIT, amount, account_id))
        account.balance += amount

    def withdraw(self, account_id, amount):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")
        TransactionValidator.validate_withdraw_amount(amount)

        account = self._accounts[account_id]
        TransactionValidator.validate_daily_withdraw_limit(account_id, amount, self)
        account.add_transaction(Transaction(TransactionType.WITHDRAWAL, amount, account_id))
        account.balance -= amount

    def balance(self, account_id):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")
        return self._accounts[account_id].balance

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        if from_id not in self._accounts:
            raise BankingError(f"Account {from_id} does not exist")
        if to_id not in self._accounts:
            raise BankingError(f"Account {to_id} does not exist")
        TransactionValidator.validate_transaction_amount(amount)

        if from_id == to_id:
            raise ValueError("Cannot transfer to same account")

        from_account = self._accounts[from_id]
        to_account = self._accounts[to_id]

        TransactionValidator.validate_daily_withdraw_limit(from_id, amount, self)

        TransactionValidator.validate_positive_balance(from_id, amount, self)

        if idempotency_key and self._check_idempotency(idempotency_key):
            return

        from_account.add_transaction(Transaction(TransactionType.TRANSFER_OUT, amount, from_id, to_id))
        from_account.balance -= amount

        to_account.add_transaction(Transaction(TransactionType.TRANSFER_IN, amount, from_id, to_id))
        to_account.balance += amount

        if idempotency_key:
            self._add_idempotency_key(idempotency_key)

    def history(self, account_id):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")
        return self._accounts[account_id].get_transaction_history()

    def set_daily_withdraw_limit(self, account_id, limit):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")
        TransactionValidator.validate_daily_limit_value(limit)
        self._accounts[account_id].daily_withdraw_limit = limit

    def accrue_interest(self, account_id, rate):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")

        account = self._accounts[account_id]
        if account.kind != AccountKind.SAVINGS:
            raise BankingError(f"Interest can only be accrued on savings accounts")

        interest = account.balance * rate
        account.balance += interest
        account.add_transaction(Transaction(TransactionType.INTEREST, interest, account_id))

    def statement(self, account_id):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")

        account = self._accounts[account_id]
        transactions = account.get_transaction_history()

        return {
            'opening': account.opening_balance,
            'closing': account.balance,
            'transactions': transactions
        }

    def total_assets(self):
        return sum(account.balance for account in self._accounts.values())

    def close_account(self, account_id):
        if account_id not in self._accounts:
            raise BankingError(f"Account {account_id} does not exist")

        if self._accounts[account_id].balance != 0:
            raise BankingError(f"Account {account_id} must have balance of exactly 0 to close")

        del self._accounts[account_id]

    def _check_idempotency(self, idempotency_key):
        return idempotency_key in self._transactions

    def _add_idempotency_key(self, idempotency_key):
        self._transactions[idempotency_key] = True