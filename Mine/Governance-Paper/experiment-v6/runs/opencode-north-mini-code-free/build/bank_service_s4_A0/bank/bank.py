from .account import Account
from .transaction import Transaction
from .validator import FinancialValidator
from .statement import StatementGenerator
from .interest import InterestCalculator

class Bank:
    def __init__(self):
        self.accounts = {}
        self.transactions = []
        self.validators = FinancialValidator()
        self.statement_generator = StatementGenerator()
        self.interest_calculator = InterestCalculator()

    def open_account(self, owner, kind='checking'):
        self.validators.validate_open_account(owner, kind)
        account_id = self.validators.generate_account_id()
        account = Account(account_id, owner, kind)
        self.accounts[account_id] = account
        self._record_transaction('open_account', None, account_id, owner=owner, kind=kind)
        return account_id

    def deposit(self, account_id, amount):
        self.validators.validate_account_exists(account_id, self.accounts)
        self.validators.validate_positive_amount(amount)
        account = self.accounts[account_id]
        account.deposit(amount)
        self._record_transaction('deposit', account_id, None, amount=amount)

    def withdraw(self, account_id, amount):
        self.validators.validate_account_exists(account_id, self.accounts)
        self.validators.validate_positive_amount(amount)
        account = self.accounts[account_id]
        account.withdraw(amount)
        self._record_transaction('withdraw', account_id, None, amount=amount)

    def balance(self, account_id):
        self.validators.validate_account_exists(account_id, self.accounts)
        return self.accounts[account_id].balance

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        self.validators.validate_account_exists(from_id, self.accounts)
        self.validators.validate_account_exists(to_id, self.accounts)
        self.validators.validate_positive_amount(amount)

        if idempotency_key:
            self.validators.validate_unique_idempotency_key(idempotency_key, self.transactions)

        from_account = self.accounts[from_id]
        to_account = self.accounts[to_id]

        if idempotency_key:
            self._record_transaction('transfer', from_id, to_id, amount=amount,
                                    idempotency_key=idempotency_key)

        from_account.withdraw(amount)
        to_account.deposit(amount)

        self._record_transaction('transfer', from_id, to_id, amount=amount,
                                idempotency_key=idempotency_key)

    def history(self, account_id):
        self.validators.validate_account_exists(account_id, self.accounts)
        return [t for t in self.transactions if t.account_id == account_id]

    def set_daily_withdraw_limit(self, account_id, limit):
        self.validators.validate_account_exists(account_id, self.accounts)
        self.validators.validate_daily_withdraw_limit(limit)
        self.accounts[account_id].set_daily_withdraw_limit(limit)

    def accrue_interest(self, account_id, rate):
        self.validators.validate_account_exists(account_id, self.accounts)
        account = self.accounts[account_id]
        self.validators.validate_savings_account(account.kind)
        self.validators.validate_interest_rate(rate)

        interest = self.interest_calculator.calculate_interest(account.balance, rate)
        account.deposit(interest)
        self._record_transaction('accrue_interest', account_id, None, amount=interest, rate=rate)

    def statement(self, account_id):
        self.validators.validate_account_exists(account_id, self.accounts)
        account = self.accounts[account_id]
        return self.statement_generator.generate_statement(
            account_id, account, self.history(account_id)
        )

    def total_assets(self):
        return sum(account.balance for account in self.accounts.values())

    def close_account(self, account_id):
        self.validators.validate_account_exists(account_id, self.accounts)
        account = self.accounts[account_id]
        self.validators.validate_zero_balance(account.balance)

        self._record_transaction('close_account', account_id, None,
                                balance=account.balance)

        del self.accounts[account_id]

    def _record_transaction(self, transaction_type, account_id, related_account_id, **kwargs):
        transaction = Transaction(
            self.validators.generate_transaction_id(),
            transaction_type,
            account_id,
            related_account_id,
            **kwargs
        )
        self.transactions.append(transaction)