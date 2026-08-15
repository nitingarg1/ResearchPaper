from __future__ import annotations

import itertools
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from .account import Account
from .constants import BALANCE_INCREASING_TRANSACTIONS, CHECKING, SAVINGS
from .exceptions import (
    AccountNotFoundError,
    AccountNotClosedError,
    DuplicateTransferError,
    InvalidAmountError,
    SavingsOnlyOperationError,
)
from .transaction import TransactionRecord


class Bank:
    def __init__(self) -> None:
        self._accounts: Dict[str, Account] = {}
        self._account_counter = itertools.count(1)
        self._txn_counter = itertools.count(1)
        self._idempotency_store: Dict[str, bool] = {}

    def _next_account_id(self) -> str:
        return f"ACC-{next(self._account_counter):04d}"

    def _next_txn_id(self) -> str:
        return f"TXN-{next(self._txn_counter):06d}"

    def _get_account(self, account_id: str) -> Account:
        if account_id not in self._accounts:
            raise AccountNotFoundError(account_id)
        return self._accounts[account_id]

    def open_account(self, owner: str, kind: str = CHECKING) -> str:
        if kind not in (CHECKING, SAVINGS):
            from .exceptions import InvalidAccountTypeError
            raise InvalidAccountTypeError(kind)
        account_id = self._next_account_id()
        account = Account(
            account_id=account_id,
            owner=owner,
            kind=kind,
        )
        self._accounts[account_id] = account
        return account_id

    def deposit(self, account_id: str, amount: float) -> TransactionRecord:
        account = self._get_account(account_id)
        txn = TransactionRecord(
            transaction_id=self._next_txn_id(),
            timestamp=datetime.now(),
            type="deposit",
            amount=amount,
            description=f"Deposit of {amount} to account {account_id}",
        )
        account.deposit(amount, txn)
        return txn

    def withdraw(self, account_id: str, amount: float) -> TransactionRecord:
        account = self._get_account(account_id)
        txn = TransactionRecord(
            transaction_id=self._next_txn_id(),
            timestamp=datetime.now(),
            type="withdrawal",
            amount=amount,
            description=f"Withdrawal of {amount} from account {account_id}",
        )
        account.withdraw(amount, txn)
        return txn

    def balance(self, account_id: str) -> float:
        account = self._get_account(account_id)
        return account.balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: float,
        idempotency_key: Optional[str] = None,
    ) -> List[TransactionRecord]:
        if idempotency_key is not None and idempotency_key in self._idempotency_store:
            raise DuplicateTransferError(idempotency_key)

        if amount <= 0:
            raise InvalidAmountError(amount)
        if from_id == to_id:
            raise ValueError("Cannot transfer to the same account.")

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)

        timestamp = datetime.now()
        txn_id_out = self._next_txn_id()
        txn_id_in = self._next_txn_id()

        txn_out = TransactionRecord(
            transaction_id=txn_id_out,
            timestamp=timestamp,
            type="transfer_out",
            amount=amount,
            description=f"Transfer of {amount} from {from_id} to {to_id}",
        )
        txn_in = TransactionRecord(
            transaction_id=txn_id_in,
            timestamp=timestamp,
            type="transfer_in",
            amount=amount,
            description=f"Transfer of {amount} from {from_id} to {to_id}",
        )

        from_account.withdraw(amount, txn_out)
        to_account.deposit(amount, txn_in)

        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = True

        return [txn_out, txn_in]

    def history(self, account_id: str) -> List[TransactionRecord]:
        account = self._get_account(account_id)
        return account.get_history()

    def set_daily_withdraw_limit(self, account_id: str, limit: float) -> None:
        account = self._get_account(account_id)
        account.set_daily_withdraw_limit(limit)

    def accrue_interest(self, account_id: str, rate: float) -> TransactionRecord:
        account = self._get_account(account_id)
        if account.kind != SAVINGS:
            raise SavingsOnlyOperationError("accrue_interest")
        if rate <= 0:
            raise InvalidAmountError(rate)

        interest_amount = account.balance * rate
        txn = TransactionRecord(
            transaction_id=self._next_txn_id(),
            timestamp=datetime.now(),
            type="interest",
            amount=interest_amount,
            description=f"Interest accrued at rate {rate} on account {account_id}",
        )
        account.deposit(interest_amount, txn)
        return txn

    def statement(self, account_id: str) -> dict:
        account = self._get_account(account_id)
        txns = account.get_history()

        if not txns:
            opening = 0.0
        else:
            first = txns[0]
            if first.type in BALANCE_INCREASING_TRANSACTIONS:
                opening = first.balance_after - first.amount
            else:
                opening = first.balance_after + first.amount

        return {
            "opening": opening,
            "closing": account.balance,
            "transactions": txns,
        }

    def total_assets(self) -> float:
        return sum(acc.balance for acc in self._accounts.values())

    def close_account(self, account_id: str) -> None:
        account = self._get_account(account_id)
        if account.balance != 0:
            raise AccountNotClosedError(account_id, account.balance)
        del self._accounts[account_id]
