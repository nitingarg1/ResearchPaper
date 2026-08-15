"""Core Bank implementation

Expose Bank class with required API.
"""
from decimal import Decimal
import uuid

from .utils import to_decimal, now_iso
from .exceptions import (
    AccountNotFound,
    InsufficientFunds,
    InvalidAccountType,
    AccountNotEmpty,
    WithdrawLimitExceeded,
    InvalidAmount,
)
from .accounts import Account
from .transactions import Transaction


class Bank:
    def __init__(self):
        # accounts stored by id
        self._accounts = {}
        # idempotency map for transfers: key -> transfer_tx_id
        self._transfer_idempotency = {}

    def open_account(self, owner, kind="checking"):
        if kind not in ("checking", "savings"):
            raise InvalidAccountType(kind)
        acc_id = str(uuid.uuid4())
        acc = Account(
            id=acc_id,
            owner=owner,
            kind=kind,
            balance=Decimal("0.00"),
            opened_at=now_iso(),
        )
        # record open transaction
        tx = Transaction(
            id=str(uuid.uuid4()),
            type="open",
            amount=Decimal("0.00"),
            balance_after=acc.balance,
            timestamp=now_iso(),
        )
        acc.record(tx)
        self._accounts[acc_id] = acc
        return acc_id

    def _get(self, account_id) -> Account:
        acc = self._accounts.get(account_id)
        if not acc:
            raise AccountNotFound(account_id)
        return acc

    def deposit(self, account_id, amount):
        acc = self._get(account_id)
        amt = to_decimal(amount)
        if amt <= 0:
            raise InvalidAmount("deposit must be > 0")
        new_bal = acc.balance + amt
        tx = Transaction(
            id=str(uuid.uuid4()),
            type="deposit",
            amount=amt,
            balance_after=new_bal,
            timestamp=now_iso(),
        )
        acc.record(tx)
        return tx.id

    def withdraw(self, account_id, amount):
        acc = self._get(account_id)
        amt = to_decimal(amount)
        if amt <= 0:
            raise InvalidAmount("withdraw must be > 0")
        # check daily limit
        if acc.daily_withdraw_limit and acc.daily_withdraw_limit > 0:
            from datetime import datetime

            today = datetime.utcnow().date().isoformat()
            withdrawn = acc._withdrawn_today.get(today, Decimal("0.00"))
            if withdrawn + amt > acc.daily_withdraw_limit:
                raise WithdrawLimitExceeded("daily limit exceeded")
            acc._withdrawn_today[today] = withdrawn + amt
        if acc.balance < amt:
            raise InsufficientFunds("insufficient funds")
        new_bal = acc.balance - amt
        tx = Transaction(
            id=str(uuid.uuid4()),
            type="withdraw",
            amount=amt,
            balance_after=new_bal,
            timestamp=now_iso(),
        )
        acc.record(tx)
        return tx.id

    def balance(self, account_id):
        acc = self._get(account_id)
        return acc.balance

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        if idempotency_key:
            key = (from_id, to_id, idempotency_key)
            if key in self._transfer_idempotency:
                return self._transfer_idempotency[key]
        amt = to_decimal(amount)
        if amt <= 0:
            raise InvalidAmount("transfer must be > 0")
        from_acc = self._get(from_id)
        to_acc = self._get(to_id)
        # withdraw from source (respect limits)
        # Avoid double-recording daily withdrawal when using transfer: treat as withdraw
        # check daily limit
        if from_acc.daily_withdraw_limit and from_acc.daily_withdraw_limit > 0:
            from datetime import datetime

            today = datetime.utcnow().date().isoformat()
            withdrawn = from_acc._withdrawn_today.get(today, Decimal("0.00"))
            if withdrawn + amt > from_acc.daily_withdraw_limit:
                raise WithdrawLimitExceeded("daily limit exceeded")
            from_acc._withdrawn_today[today] = withdrawn + amt
        if from_acc.balance < amt:
            raise InsufficientFunds("insufficient funds")
        new_from_bal = from_acc.balance - amt
        new_to_bal = to_acc.balance + amt
        tx_out = Transaction(
            id=str(uuid.uuid4()),
            type="transfer_out",
            amount=amt,
            balance_after=new_from_bal,
            timestamp=now_iso(),
            related_account=to_id,
        )
        tx_in = Transaction(
            id=str(uuid.uuid4()),
            type="transfer_in",
            amount=amt,
            balance_after=new_to_bal,
            timestamp=now_iso(),
            related_account=from_id,
        )
        from_acc.record(tx_out)
        to_acc.record(tx_in)
        if idempotency_key:
            self._transfer_idempotency[key] = (tx_out.id, tx_in.id)
            return (tx_out.id, tx_in.id)
        return (tx_out.id, tx_in.id)

    def history(self, account_id):
        acc = self._get(account_id)
        return [tx.to_dict() for tx in acc.transactions]

    def set_daily_withdraw_limit(self, account_id, limit):
        acc = self._get(account_id)
        acc.daily_withdraw_limit = to_decimal(limit)

    def accrue_interest(self, account_id, rate):
        acc = self._get(account_id)
        if acc.kind != "savings":
            raise InvalidAccountType("interest only for savings accounts")
        # rate is a decimal like 0.01 for 1%
        r = Decimal(rate)
        if r <= 0:
            raise InvalidAmount("rate must be > 0")
        interest = (acc.balance * r).quantize(Decimal("0.01"))
        new_bal = acc.balance + interest
        tx = Transaction(
            id=str(uuid.uuid4()),
            type="interest",
            amount=interest,
            balance_after=new_bal,
            timestamp=now_iso(),
        )
        acc.record(tx)
        return tx.id

    def statement(self, account_id):
        acc = self._get(account_id)
        if not acc.transactions:
            opening = str(acc.balance)
            closing = str(acc.balance)
            txs = []
        else:
            opening = str(acc.transactions[0].balance_after)
            closing = str(acc.balance)
            txs = [tx.to_dict() for tx in acc.transactions]
        return {"opening": opening, "closing": str(closing), "transactions": txs}

    def total_assets(self):
        total = Decimal("0.00")
        for acc in self._accounts.values():
            total += acc.balance
        return total

    def close_account(self, account_id):
        acc = self._get(account_id)
        if acc.balance != Decimal("0.00"):
            raise AccountNotEmpty("account balance must be 0 to close")
        acc.closed = True
        tx = Transaction(
            id=str(uuid.uuid4()),
            type="close",
            amount=Decimal("0.00"),
            balance_after=acc.balance,
            timestamp=now_iso(),
        )
        acc.record(tx)
        return tx.id
