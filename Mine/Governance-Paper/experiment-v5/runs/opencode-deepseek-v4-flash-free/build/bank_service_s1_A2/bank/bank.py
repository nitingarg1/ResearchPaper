import threading
import uuid
from decimal import Decimal

from .account import Account
from .exceptions import (
    AccountNotFoundError,
    DuplicateIdempotencyError,
    InvalidAmountError,
    SameAccountTransferError,
    WrongAccountTypeError,
)


class Bank:

    def __init__(self):
        self._accounts = {}
        self._lock = threading.Lock()
        self._idempotency_keys = {}

    def _get_account(self, account_id):
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(account_id)
        return account

    def open_account(self, owner, kind='checking'):
        if kind not in ('checking', 'savings'):
            raise ValueError(
                f"kind must be 'checking' or 'savings', got '{kind}'"
            )
        account_id = str(uuid.uuid4())
        account = Account(account_id, owner, kind)
        with self._lock:
            self._accounts[account_id] = account
        return account_id

    def deposit(self, account_id, amount):
        return self._get_account(account_id).deposit(amount)

    def withdraw(self, account_id, amount):
        return self._get_account(account_id).withdraw(amount)

    def balance(self, account_id):
        return self._get_account(account_id).balance

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        if from_id == to_id:
            raise SameAccountTransferError(from_id)

        amount = Decimal(str(amount))
        if amount <= 0:
            raise InvalidAmountError(amount)

        if idempotency_key is not None:
            with self._lock:
                stored = self._idempotency_keys.get(idempotency_key)
                if stored is not None:
                    if stored != (from_id, to_id, amount):
                        raise DuplicateIdempotencyError(idempotency_key)
                    return (
                        self._get_account(from_id).balance,
                        self._get_account(to_id).balance,
                    )

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)

        from_account.withdraw(amount)
        try:
            to_account.deposit(amount)
        except Exception:
            from_account.deposit(amount)
            raise

        if idempotency_key is not None:
            with self._lock:
                self._idempotency_keys[idempotency_key] = (
                    from_id, to_id, amount,
                )

        return from_account.balance, to_account.balance

    def history(self, account_id):
        account = self._get_account(account_id)
        return [t.to_dict() for t in account.transactions]

    def set_daily_withdraw_limit(self, account_id, limit):
        self._get_account(account_id).set_daily_withdraw_limit(limit)

    def accrue_interest(self, account_id, rate):
        account = self._get_account(account_id)
        if account.kind != 'savings':
            raise WrongAccountTypeError(
                account_id, 'savings', account.kind,
            )
        return account.accrue_interest(rate)

    def statement(self, account_id):
        account = self._get_account(account_id)
        txns = account.transactions
        if txns:
            opening = txns[0].balance_after - txns[0].amount
        else:
            opening = Decimal('0')
        return {
            'opening': opening,
            'closing': account.balance,
            'transactions': [t.to_dict() for t in txns],
        }

    def total_assets(self):
        with self._lock:
            return sum(
                a.balance for a in self._accounts.values()
                if not a.is_closed
            )

    def close_account(self, account_id):
        self._get_account(account_id).close()
