from datetime import date
from decimal import Decimal
from uuid import uuid4

from .exceptions import (
    AccountClosedError,
    DailyLimitExceededError,
    InsufficientFundsError,
    InvalidAmountError,
    OperationNotAllowedError,
)
from .transaction import Transaction


class Account:
    def __init__(self, owner, kind):
        self.account_id = str(uuid4())
        self.owner = owner
        self.kind = kind
        self.balance = Decimal("0")
        self.is_open = True
        self.daily_withdraw_limit = None
        self._today_withdrawals = Decimal("0")
        self._last_withdraw_date = None
        self.transactions = []

        self._record_transaction(
            "account_opened", Decimal("0"), f"Account opened for {owner}"
        )

    def _record_transaction(self, txn_type, amount, description=None):
        txn = Transaction(self.account_id, txn_type, amount, description)
        self.transactions.append(txn)
        return txn

    def _check_and_apply_daily_limit(self, amount):
        today = date.today()
        if self._last_withdraw_date != today:
            self._today_withdrawals = Decimal("0")
            self._last_withdraw_date = today
        if self.daily_withdraw_limit is not None:
            if self._today_withdrawals + amount > self.daily_withdraw_limit:
                raise DailyLimitExceededError(
                    self.daily_withdraw_limit, self._today_withdrawals + amount
                )
        self._today_withdrawals += amount

    def deposit(self, amount):
        if not self.is_open:
            raise AccountClosedError("Account is closed")
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive")
        amount = Decimal(str(amount))
        self.balance += amount
        self._record_transaction("deposit", amount, f"Deposit of {amount}")
        return self.balance

    def withdraw(self, amount):
        if not self.is_open:
            raise AccountClosedError("Account is closed")
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive")
        amount = Decimal(str(amount))
        if amount > self.balance:
            raise InsufficientFundsError(self.balance, amount)
        self._check_and_apply_daily_limit(amount)
        self.balance -= amount
        self._record_transaction("withdrawal", amount, f"Withdrawal of {amount}")
        return self.balance

    def get_balance(self):
        return self.balance

    def get_history(self):
        return [t.to_dict() for t in self.transactions]

    def get_statement(self):
        return {
            "opening": Decimal("0"),
            "closing": self.balance,
            "transactions": [t.to_dict() for t in self.transactions],
        }

    def close(self):
        if not self.is_open:
            raise AccountClosedError("Account is already closed")
        if self.balance != 0:
            raise OperationNotAllowedError(
                f"Cannot close account with non-zero balance: {self.balance}"
            )
        self.is_open = False
        self._record_transaction(
            "account_closed", Decimal("0"), "Account closed"
        )
