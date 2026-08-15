import threading
from datetime import date
from decimal import Decimal

from .exceptions import (
    AccountClosedError,
    DailyLimitExceededError,
    InsufficientFundsError,
    InvalidAmountError,
    NonZeroBalanceError,
)
from .transaction import Transaction


class Account:

    def __init__(self, account_id, owner, kind='checking'):
        self.account_id = account_id
        self.owner = owner
        self.kind = kind
        self._balance = Decimal('0')
        self._closed = False
        self._lock = threading.Lock()
        self._transactions = []
        self._daily_withdraw_limit = None
        self._today_date = None
        self._today_withdrawn = Decimal('0')

    @property
    def balance(self):
        return self._balance

    @property
    def is_closed(self):
        return self._closed

    @property
    def transactions(self):
        return list(self._transactions)

    def _require_open(self):
        if self._closed:
            raise AccountClosedError(self.account_id)

    def _validate_amount(self, amount):
        if not isinstance(amount, (int, float, Decimal)):
            raise InvalidAmountError(amount)
        d = Decimal(str(amount))
        if d <= 0:
            raise InvalidAmountError(amount)
        return d

    def _check_daily_limit(self, amount, today):
        if self._daily_withdraw_limit is None:
            return
        if today != self._today_date:
            self._today_date = today
            self._today_withdrawn = Decimal('0')
        projected = self._today_withdrawn + amount
        if projected > self._daily_withdraw_limit:
            raise DailyLimitExceededError(
                self.account_id, self._daily_withdraw_limit, projected,
            )

    def _record(self, type_, amount, balance_after, description=''):
        txn = Transaction(type_, amount, balance_after, description)
        self._transactions.append(txn)
        return txn

    def deposit(self, amount):
        with self._lock:
            self._require_open()
            amount = self._validate_amount(amount)
            self._balance += amount
            self._record('deposit', amount, self._balance)
            return self._balance

    def withdraw(self, amount):
        with self._lock:
            self._require_open()
            amount = self._validate_amount(amount)
            if amount > self._balance:
                raise InsufficientFundsError(
                    self.account_id, self._balance, amount,
                )
            today = date.today()
            self._check_daily_limit(amount, today)
            self._balance -= amount
            self._today_withdrawn += amount
            self._record('withdraw', amount, self._balance)
            return self._balance

    def set_daily_withdraw_limit(self, limit):
        with self._lock:
            if limit is not None:
                limit = Decimal(str(limit))
                if limit < 0:
                    raise InvalidAmountError(limit)
            self._daily_withdraw_limit = limit

    def accrue_interest(self, rate):
        with self._lock:
            self._require_open()
            rate = Decimal(str(rate))
            if rate < 0:
                raise InvalidAmountError(rate)
            interest = (self._balance * rate).quantize(Decimal('0.01'))
            if interest > 0:
                self._balance += interest
                self._record('interest', interest, self._balance)
            return self._balance

    def close(self):
        with self._lock:
            if self._balance != 0:
                raise NonZeroBalanceError(self.account_id, self._balance)
            self._closed = True
