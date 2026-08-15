import uuid
import math
from datetime import datetime, date

from .errors import (
    AccountClosedError,
    InvalidAmountError,
    InsufficientFundsError,
    DailyWithdrawLimitExceededError,
    OperationNotAllowedError,
)


def validate_positive_amount(amount):
    if not isinstance(amount, (int, float)):
        raise InvalidAmountError(
            f"Amount must be a number, got {type(amount).__name__}"
        )
    if amount <= 0:
        raise InvalidAmountError(f"Amount must be positive, got {amount}")
    if math.isnan(amount) or math.isinf(amount):
        raise InvalidAmountError(f"Amount must be finite, got {amount}")


def validate_non_negative_amount(amount):
    if not isinstance(amount, (int, float)):
        raise InvalidAmountError(
            f"Amount must be a number, got {type(amount).__name__}"
        )
    if amount < 0:
        raise InvalidAmountError(f"Amount must be non-negative, got {amount}")
    if math.isnan(amount) or math.isinf(amount):
        raise InvalidAmountError(f"Amount must be finite, got {amount}")


class Account:
    def __init__(self, owner, kind):
        self.account_id = str(uuid.uuid4())
        self.owner = owner
        self.kind = kind
        self.balance = 0.0
        self.is_open = True
        self.transactions = []
        self.daily_withdraw_limit = None
        self._daily_withdrawn = {}

        self._add_transaction(
            'account_opened', 0, self.balance,
            f"Account opened by {owner}"
        )

    def _add_transaction(self, txn_type, amount, balance_after, description=""):
        record = {
            'type': txn_type,
            'amount': amount,
            'timestamp': datetime.now().isoformat(),
            'balance': balance_after,
            'description': description,
        }
        self.transactions.append(record)
        return record

    def _ensure_open(self):
        if not self.is_open:
            raise AccountClosedError(
                f"Account {self.account_id} is closed"
            )

    def _check_daily_limit(self, amount, txn_date=None):
        if self.daily_withdraw_limit is None:
            return
        if txn_date is None:
            txn_date = date.today()
        withdrawn_today = self._daily_withdrawn.get(txn_date, 0)
        if withdrawn_today + amount > self.daily_withdraw_limit:
            raise DailyWithdrawLimitExceededError(
                f"Daily withdraw limit of {self.daily_withdraw_limit} "
                f"would be exceeded: {withdrawn_today} already withdrawn today"
            )

    def _record_withdrawal_for_limit(self, amount, txn_date=None):
        if self.daily_withdraw_limit is None:
            return
        if txn_date is None:
            txn_date = date.today()
        self._daily_withdrawn[txn_date] = (
            self._daily_withdrawn.get(txn_date, 0) + amount
        )

    def deposit(self, amount, txn_type='deposit', description=None):
        validate_positive_amount(amount)
        self._ensure_open()
        self.balance += amount
        if description is None:
            description = f"Deposit of {amount}"
        return self._add_transaction(txn_type, amount, self.balance, description)

    def withdraw(self, amount, txn_type='withdrawal', description=None):
        validate_positive_amount(amount)
        self._ensure_open()
        if amount > self.balance:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={self.balance}, withdrawal={amount}"
            )
        self._check_daily_limit(amount)
        self.balance -= amount
        self._record_withdrawal_for_limit(amount)
        if description is None:
            description = f"Withdrawal of {amount}"
        return self._add_transaction(txn_type, -amount, self.balance, description)

    def get_balance(self):
        self._ensure_open()
        return self.balance

    def close(self):
        self._ensure_open()
        if self.balance != 0:
            raise OperationNotAllowedError(
                f"Cannot close account {self.account_id}: "
                f"balance is {self.balance}, must be 0"
            )
        self.is_open = False
        self._add_transaction(
            'account_closed', 0, self.balance, "Account closed"
        )

    def get_history(self):
        return list(self.transactions)

    def accrue_interest(self, rate):
        if self.kind != 'savings':
            raise OperationNotAllowedError(
                f"Interest can only be accrued on savings accounts, "
                f"got {self.kind!r}"
            )
        validate_non_negative_amount(rate)
        interest = round(self.balance * rate, 2)
        if interest > 0:
            self.balance += interest
        return self._add_transaction(
            'interest', interest, self.balance,
            f"Interest accrued at rate {rate}"
        )

    def get_statement(self):
        return {
            'opening': 0.0,
            'closing': self.balance,
            'transactions': list(self.transactions),
        }
