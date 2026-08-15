from decimal import Decimal
from datetime import date, datetime, timezone
from typing import Optional, List
import uuid

from bank.transaction import TransactionRecord
from bank.exceptions import *


class Account:
    def __init__(self, account_id: str, owner: str, kind: str):
        if kind not in ('checking', 'savings'):
            raise InvalidAccountKindError(
                f"Account kind must be 'checking' or 'savings', got '{kind}'"
            )
        self.account_id = account_id
        self.owner = owner
        self.kind = kind
        self.balance = Decimal('0')
        self.is_open = True
        self.daily_withdraw_limit: Optional[Decimal] = None
        self.transactions: List[TransactionRecord] = []
        self._daily_withdrawals: dict[date, Decimal] = {}

    def _require_open(self):
        if not self.is_open:
            raise AccountNotActiveError(f"Account {self.account_id} is closed")

    def _record(
        self,
        type_: str,
        amount: Decimal,
        balance_after: Decimal,
        description: Optional[str] = None,
        reference_id: Optional[str] = None,
    ) -> TransactionRecord:
        txn = TransactionRecord(
            transaction_id=str(uuid.uuid4()),
            account_id=self.account_id,
            type=type_,
            amount=amount,
            balance_after=balance_after,
            timestamp=datetime.now(timezone.utc),
            description=description,
            reference_id=reference_id,
        )
        self.transactions.append(txn)
        return txn

    def deposit(self, amount: Decimal) -> TransactionRecord:
        return self._credit(amount, 'deposit')

    def _credit(
        self,
        amount: Decimal,
        type_: str,
        reference_id: Optional[str] = None,
    ) -> TransactionRecord:
        self._require_open()
        if amount <= 0:
            raise InvalidAmountError("Amount must be positive")
        self.balance += amount
        return self._record(type_, amount, self.balance, reference_id=reference_id)

    def withdraw(self, amount: Decimal) -> TransactionRecord:
        self._require_open()
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={self.balance}, withdrawal={amount}"
            )
        today = date.today()
        today_total = self._daily_withdrawals.get(today, Decimal('0'))
        if self.daily_withdraw_limit is not None and today_total + amount > self.daily_withdraw_limit:
            raise DailyLimitExceededError(
                f"Daily withdrawal limit of {self.daily_withdraw_limit} "
                f"would be exceeded by transaction of {amount}"
            )
        self.balance -= amount
        self._daily_withdrawals[today] = today_total + amount
        return self._record('withdraw', -amount, self.balance)

    def accrue_interest(self, rate: Decimal) -> Optional[TransactionRecord]:
        self._require_open()
        if self.kind != 'savings':
            raise SavingsOnlyError(
                "Interest can only be accrued on savings accounts"
            )
        if rate < 0:
            raise InvalidAmountError("Interest rate must be non-negative")
        interest = (self.balance * rate).quantize(Decimal('0.01'))
        if interest <= 0:
            return None
        self.balance += interest
        return self._record('interest', interest, self.balance)
