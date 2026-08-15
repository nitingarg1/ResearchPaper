import threading
from decimal import Decimal, InvalidOperation
from datetime import datetime, date
from typing import Optional

from .errors import (
    AccountNotFoundError,
    InsufficientFundsError,
    InvalidAmountError,
    AccountClosedError,
    DailyLimitExceededError,
    SavingsOnlyError,
    NonZeroBalanceError,
    IdempotencyConflictError,
)
from .transaction import Transaction
from .account import Account


class Bank:
    def __init__(self):
        self._lock = threading.Lock()
        self._accounts: dict[int, Account] = {}
        self._transactions: dict[int, list[Transaction]] = {}
        self._next_id: int = 1
        self._idempotency_keys: dict[str, tuple[int, int, Decimal, Transaction, Transaction]] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _to_decimal(amount) -> Decimal:
        try:
            d = Decimal(str(amount))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise InvalidAmountError(amount) from exc
        return d.quantize(Decimal("0.01"))

    def _validate_amount(self, amount) -> Decimal:
        d = self._to_decimal(amount)
        if d <= 0:
            raise InvalidAmountError(amount)
        return d

    def _require_account(self, account_id: int) -> Account:
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(account_id)
        return account

    def _require_open_account(self, account_id: int) -> Account:
        account = self._require_account(account_id)
        if not account.is_open:
            raise AccountClosedError(account_id)
        return account

    def _record(self, account_id: int, txn: Transaction) -> None:
        self._transactions.setdefault(account_id, []).append(txn)

    def _check_daily_limit(self, account: Account, amount: Decimal) -> None:
        today = date.today()
        if account._today_date != today:
            account._today_date = today
            account._today_withdrawn = Decimal("0")
        if account.daily_withdraw_limit is not None:
            new_total = account._today_withdrawn + amount
            if new_total > account.daily_withdraw_limit:
                raise DailyLimitExceededError(
                    account.account_id,
                    account.daily_withdraw_limit,
                    new_total,
                )
            account._today_withdrawn = new_total

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> int:
        if kind not in ("checking", "savings"):
            raise ValueError(
                f"Account kind must be 'checking' or 'savings', got {kind!r}"
            )
        with self._lock:
            account_id = self._next_id
            self._next_id += 1
            account = Account(account_id=account_id, owner=owner, kind=kind)
            self._accounts[account_id] = account
            self._transactions[account_id] = []
        return account_id

    def deposit(self, account_id: int, amount) -> Transaction:
        amount = self._validate_amount(amount)
        with self._lock:
            account = self._require_open_account(account_id)
            account.balance += amount
            txn = Transaction(
                timestamp=datetime.now(),
                txn_type="deposit",
                amount=amount,
                balance_after=account.balance,
            )
            self._record(account_id, txn)
        return txn

    def withdraw(self, account_id: int, amount) -> Transaction:
        amount = self._validate_amount(amount)
        with self._lock:
            account = self._require_open_account(account_id)
            if account.balance < amount:
                raise InsufficientFundsError(account_id, account.balance, amount)
            self._check_daily_limit(account, amount)
            account.balance -= amount
            txn = Transaction(
                timestamp=datetime.now(),
                txn_type="withdrawal",
                amount=amount,
                balance_after=account.balance,
            )
            self._record(account_id, txn)
        return txn

    def balance(self, account_id: int) -> Decimal:
        return self._require_account(account_id).balance

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount,
        idempotency_key: Optional[str] = None,
    ):
        amount = self._validate_amount(amount)
        with self._lock:
            if idempotency_key is not None:
                cached = self._idempotency_keys.get(idempotency_key)
                if cached is not None:
                    f, t, a, ftxn, ttxn = cached
                    if f != from_id or t != to_id or a != amount:
                        raise IdempotencyConflictError(
                            idempotency_key, f, t, a
                        )
                    return ftxn, ttxn

            from_acct = self._require_open_account(from_id)
            to_acct = self._require_open_account(to_id)
            if from_acct.balance < amount:
                raise InsufficientFundsError(
                    from_id, from_acct.balance, amount
                )

            self._check_daily_limit(from_acct, amount)

            from_acct.balance -= amount
            to_acct.balance += amount

            now = datetime.now()
            ftxn = Transaction(
                timestamp=now,
                txn_type="transfer_out",
                amount=amount,
                balance_after=from_acct.balance,
                description=f"Transfer to account {to_id}",
                idempotency_key=idempotency_key,
            )
            ttxn = Transaction(
                timestamp=now,
                txn_type="transfer_in",
                amount=amount,
                balance_after=to_acct.balance,
                description=f"Transfer from account {from_id}",
                idempotency_key=idempotency_key,
            )
            self._record(from_id, ftxn)
            self._record(to_id, ttxn)

            if idempotency_key is not None:
                self._idempotency_keys[idempotency_key] = (
                    from_id,
                    to_id,
                    amount,
                    ftxn,
                    ttxn,
                )

        return ftxn, ttxn

    def history(self, account_id: int) -> list[Transaction]:
        self._require_account(account_id)
        return list(self._transactions.get(account_id, []))

    def set_daily_withdraw_limit(self, account_id: int, limit) -> None:
        limit = self._validate_amount(limit)
        with self._lock:
            account = self._require_open_account(account_id)
            account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: int, rate) -> Transaction:
        rate = self._validate_amount(rate)
        with self._lock:
            account = self._require_open_account(account_id)
            if account.kind != "savings":
                raise SavingsOnlyError(account_id)
            interest = (account.balance * rate).quantize(Decimal("0.01"))
            account.balance += interest
            txn = Transaction(
                timestamp=datetime.now(),
                txn_type="interest",
                amount=interest,
                balance_after=account.balance,
                description=f"Interest at rate {rate}",
            )
            self._record(account_id, txn)
        return txn

    def statement(self, account_id: int) -> dict:
        account = self._require_account(account_id)
        txns = self.history(account_id)
        opening = Decimal("0")
        if txns:
            opening = (txns[0].balance_after - txns[0].amount).quantize(
                Decimal("0.01")
            )
        return {
            "opening": opening,
            "closing": account.balance,
            "transactions": txns,
        }

    def total_assets(self) -> Decimal:
        with self._lock:
            return sum(
                (a.balance for a in self._accounts.values()),
                Decimal("0"),
            )

    def close_account(self, account_id: int) -> Transaction:
        with self._lock:
            account = self._require_open_account(account_id)
            if account.balance != 0:
                raise NonZeroBalanceError(account_id, account.balance)
            account.is_open = False
            txn = Transaction(
                timestamp=datetime.now(),
                txn_type="close",
                amount=Decimal("0"),
                balance_after=Decimal("0"),
                description="Account closed",
            )
            self._record(account_id, txn)
        return txn
