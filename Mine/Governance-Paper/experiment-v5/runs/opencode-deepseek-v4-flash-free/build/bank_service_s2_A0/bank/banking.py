from decimal import Decimal
from typing import Optional, List, Dict
import uuid

from bank.account import Account
from bank.transaction import TransactionRecord
from bank.exceptions import *


class Bank:
    def __init__(self):
        self._accounts: Dict[str, Account] = {}
        self._idempotency_results: Dict[str, object] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _lookup(self, account_id: str) -> Account:
        if account_id not in self._accounts:
            raise AccountNotFoundError(f"Account {account_id} not found")
        return self._accounts[account_id]

    def _require_active(self, account_id: str) -> Account:
        account = self._lookup(account_id)
        if not account.is_open:
            raise AccountNotActiveError(f"Account {account_id} is closed")
        return account

    @staticmethod
    def _to_decimal(value) -> Decimal:
        try:
            return Decimal(str(value))
        except Exception:
            raise InvalidAmountError(f"Invalid amount: {value!r}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        account_id = str(uuid.uuid4())
        self._accounts[account_id] = Account(account_id, owner, kind)
        return account_id

    def deposit(self, account_id: str, amount) -> TransactionRecord:
        account = self._require_active(account_id)
        return account.deposit(self._to_decimal(amount))

    def withdraw(self, account_id: str, amount) -> TransactionRecord:
        account = self._require_active(account_id)
        return account.withdraw(self._to_decimal(amount))

    def balance(self, account_id: str) -> Decimal:
        return self._lookup(account_id).balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount,
        idempotency_key: Optional[str] = None,
    ):
        if idempotency_key is not None and idempotency_key in self._idempotency_results:
            return self._idempotency_results[idempotency_key]

        d = self._to_decimal(amount)
        if d <= 0:
            raise InvalidAmountError("Transfer amount must be positive")

        from_acct = self._require_active(from_id)
        to_acct = self._require_active(to_id)

        withdraw_txn = from_acct.withdraw(d)

        deposit_txn = to_acct._credit(
            d,
            'transfer_in',
            reference_id=withdraw_txn.transaction_id,
        )
        withdraw_txn.reference_id = deposit_txn.transaction_id

        result = (withdraw_txn, deposit_txn)

        if idempotency_key is not None:
            self._idempotency_results[idempotency_key] = result

        return result

    def history(self, account_id: str) -> List[TransactionRecord]:
        return list(self._lookup(account_id).transactions)

    def set_daily_withdraw_limit(self, account_id: str, limit):
        account = self._lookup(account_id)
        if limit is not None:
            d = self._to_decimal(limit)
            if d < 0:
                raise InvalidAmountError(
                    "Daily withdrawal limit must be non-negative"
                )
            account.daily_withdraw_limit = d
        else:
            account.daily_withdraw_limit = None

    def accrue_interest(self, account_id: str, rate) -> Optional[TransactionRecord]:
        account = self._require_active(account_id)
        return account.accrue_interest(self._to_decimal(rate))

    def statement(self, account_id: str) -> dict:
        account = self._lookup(account_id)
        txns = list(account.transactions)
        if txns:
            opening = txns[0].balance_after - txns[0].amount
        else:
            opening = Decimal('0')
        return {
            'opening': opening,
            'closing': account.balance,
            'transactions': txns,
        }

    def total_assets(self) -> Decimal:
        return sum(a.balance for a in self._accounts.values())

    def close_account(self, account_id: str):
        account = self._lookup(account_id)
        if not account.is_open:
            raise AccountNotActiveError(f"Account {account_id} is already closed")
        if account.balance != 0:
            raise BalanceNotZeroError(
                f"Cannot close account with non-zero balance: {account.balance}"
            )
        account.is_open = False
        account._record('close', Decimal('0'), Decimal('0'))
