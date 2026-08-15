from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_DOWN
from threading import Lock
from typing import Optional

from bank.constants import AccountType, MAX_DECIMAL_PLACES, TransactionType
from bank.exceptions import (
    AccountClosedError,
    AccountNotFoundError,
    DailyLimitExceededError,
    InsufficientFundsError,
    ValidationError,
)
from bank.models import Account, Transaction


def _quantize(d: Decimal) -> Decimal:
    return d.quantize(Decimal("0.01"), rounding=ROUND_DOWN)


def _validate_amount(amount: Decimal) -> None:
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))
    if amount <= 0:
        raise ValidationError("Amount must be positive")
    if amount.as_tuple().exponent < -MAX_DECIMAL_PLACES:
        raise ValidationError(f"Amount must have at most {MAX_DECIMAL_PLACES} decimal places")
    return amount


def _validate_non_negative_amount(amount: Decimal) -> None:
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))
    if amount < 0:
        raise ValidationError("Amount must be non-negative")
    if amount.as_tuple().exponent < -MAX_DECIMAL_PLACES:
        raise ValidationError(f"Amount must have at most {MAX_DECIMAL_PLACES} decimal places")
    return amount


class Bank:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._transactions: list[Transaction] = []
        self._lock = Lock()
        self._idempotency_store: set[str] = set()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_account(self, account_id: str) -> Account:
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(account_id)
        return account

    def _require_open(self, account: Account) -> None:
        if not account.is_open:
            raise AccountClosedError(account.account_id)

    def _reset_daily_if_needed(self, account: Account) -> None:
        today = date.today()
        if account.daily_date != today:
            account.daily_withdrawn = Decimal("0")
            account.daily_date = today

    def _check_daily_limit(self, account: Account, amount: Decimal) -> None:
        self._reset_daily_if_needed(account)
        if account.daily_withdrawn + amount > account.daily_withdraw_limit:
            raise DailyLimitExceededError(
                account.account_id,
                str(account.daily_withdraw_limit),
                str(account.daily_withdrawn),
                str(amount),
            )

    def _add_transaction(
        self,
        account_id: str,
        ttype: TransactionType,
        amount: Decimal,
        balance_after: Decimal,
        description: str,
        idempotency_key: Optional[str] = None,
        related_account_id: Optional[str] = None,
    ) -> Transaction:
        txn = Transaction(
            account_id=account_id,
            type=ttype,
            amount=amount,
            balance_after=balance_after,
            description=description,
            idempotency_key=idempotency_key,
            related_account_id=related_account_id,
        )
        self._transactions.append(txn)
        return txn

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> str:
        if not isinstance(owner, str) or not owner.strip():
            raise ValidationError("Owner must be a non-empty string")
        try:
            atype = AccountType(kind)
        except ValueError:
            raise ValidationError(f"Invalid account kind: {kind!r}; must be 'checking' or 'savings'")

        account = Account(owner=owner.strip(), kind=atype)
        with self._lock:
            self._accounts[account.account_id] = account
        return account.account_id

    def deposit(self, account_id: str, amount: Decimal) -> None:
        amount = _validate_amount(amount)
        with self._lock:
            account = self._get_account(account_id)
            self._require_open(account)
            account.balance += amount
            account.balance = _quantize(account.balance)
            self._add_transaction(
                account_id=account_id,
                ttype=TransactionType.DEPOSIT,
                amount=amount,
                balance_after=account.balance,
                description=f"Deposit of {amount}",
            )

    def withdraw(self, account_id: str, amount: Decimal) -> None:
        amount = _validate_amount(amount)
        with self._lock:
            account = self._get_account(account_id)
            self._require_open(account)
            self._check_daily_limit(account, amount)
            if account.balance < amount:
                raise InsufficientFundsError(account_id, str(account.balance), str(amount))
            account.balance -= amount
            account.balance = _quantize(account.balance)
            account.daily_withdrawn += amount
            self._add_transaction(
                account_id=account_id,
                ttype=TransactionType.WITHDRAWAL,
                amount=amount,
                balance_after=account.balance,
                description=f"Withdrawal of {amount}",
            )

    def balance(self, account_id: str) -> Decimal:
        with self._lock:
            account = self._get_account(account_id)
            return account.balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: Decimal,
        idempotency_key: Optional[str] = None,
    ) -> None:
        amount = _validate_amount(amount)
        if from_id == to_id:
            raise ValidationError("Cannot transfer to the same account")

        if idempotency_key is not None:
            with self._lock:
                if idempotency_key in self._idempotency_store:
                    return
                self._idempotency_store.add(idempotency_key)

        with self._lock:
            sender = self._get_account(from_id)
            receiver = self._get_account(to_id)
            self._require_open(sender)
            self._require_open(receiver)
            self._check_daily_limit(sender, amount)
            if sender.balance < amount:
                raise InsufficientFundsError(from_id, str(sender.balance), str(amount))
            sender.balance -= amount
            sender.balance = _quantize(sender.balance)
            sender.daily_withdrawn += amount
            receiver.balance += amount
            receiver.balance = _quantize(receiver.balance)
            self._add_transaction(
                account_id=from_id,
                ttype=TransactionType.TRANSFER_OUT,
                amount=amount,
                balance_after=sender.balance,
                description=f"Transfer of {amount} to {to_id}",
                idempotency_key=idempotency_key,
                related_account_id=to_id,
            )
            self._add_transaction(
                account_id=to_id,
                ttype=TransactionType.TRANSFER_IN,
                amount=amount,
                balance_after=receiver.balance,
                description=f"Transfer of {amount} from {from_id}",
                idempotency_key=idempotency_key,
                related_account_id=from_id,
            )

    def history(self, account_id: str) -> list[dict]:
        with self._lock:
            self._get_account(account_id)
            return [
                t.to_dict()
                for t in self._transactions
                if t.account_id == account_id
            ]

    def set_daily_withdraw_limit(self, account_id: str, limit: Decimal) -> None:
        limit = _validate_non_negative_amount(limit)
        with self._lock:
            account = self._get_account(account_id)
            self._require_open(account)
            account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate: Decimal) -> None:
        rate = _validate_non_negative_amount(rate)
        with self._lock:
            account = self._get_account(account_id)
            self._require_open(account)
            if account.kind != AccountType.SAVINGS:
                raise ValidationError("Interest can only be accrued on savings accounts")
            interest = (account.balance * rate).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
            if interest > 0:
                account.balance += interest
                account.balance = _quantize(account.balance)
                self._add_transaction(
                    account_id=account_id,
                    ttype=TransactionType.INTEREST,
                    amount=interest,
                    balance_after=account.balance,
                    description=f"Interest accrued at rate {rate}",
                )

    def statement(self, account_id: str) -> dict:
        with self._lock:
            self._get_account(account_id)
            txns = [
                t.to_dict()
                for t in self._transactions
                if t.account_id == account_id
            ]
            closing = self._get_account(account_id).balance
            return {
                "opening": Decimal("0"),
                "closing": closing,
                "transactions": txns,
            }

    def total_assets(self) -> Decimal:
        with self._lock:
            return sum(
                (a.balance for a in self._accounts.values() if a.is_open),
                Decimal("0"),
            )

    def close_account(self, account_id: str) -> None:
        with self._lock:
            account = self._get_account(account_id)
            if not account.is_open:
                raise AccountClosedError(account_id)
            if account.balance != 0:
                raise ValidationError(
                    f"Cannot close account {account_id}: balance is {account.balance}, must be 0"
                )
            account.is_open = False
            account.closed_at = datetime.now(timezone.utc)
            self._add_transaction(
                account_id=account_id,
                ttype=TransactionType.CLOSURE_PAYOUT,
                amount=Decimal("0"),
                balance_after=Decimal("0"),
                description=f"Account {account_id} closed",
            )
