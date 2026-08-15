from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from bank.accounts import AccountRepository
from bank.exceptions import DuplicateIdempotencyError
from bank.ledger import Ledger
from bank.models import IdempotencyRecord, Transaction
from bank.operations import OperationsFacade
from bank.validation import normalize_amount


class Bank:
    def __init__(self):
        self._repo = AccountRepository()
        self._ledger = Ledger()
        self._idempotency: dict[str, IdempotencyRecord] = {}
        self._idempotency_txns: Dict[str, Tuple[Transaction, Transaction]] = {}
        self._operations = OperationsFacade()

    def open_account(self, owner: str, kind: str = "checking") -> str:
        return self._operations.open_account(
            self._repo, self._ledger, owner, kind
        )

    def deposit(
        self, account_id: str, amount
    ) -> Transaction:
        return self._operations.deposit(
            self._repo, self._ledger, account_id, amount
        )

    def withdraw(
        self, account_id: str, amount
    ) -> Transaction:
        return self._operations.withdraw(
            self._repo, self._ledger, account_id, amount
        )

    def balance(self, account_id: str) -> Decimal:
        return self._operations.balance(self._repo, account_id)

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount,
        idempotency_key: Optional[str] = None,
    ) -> Tuple[Transaction, Transaction]:
        return self._operations.transfer(
            self._repo,
            self._ledger,
            self._idempotency,
            self._idempotency_txns,
            from_id,
            to_id,
            amount,
            idempotency_key,
        )

    def history(self, account_id: str) -> List[Transaction]:
        return self._operations.history(self._repo, self._ledger, account_id)

    def set_daily_withdraw_limit(
        self,
        account_id: str,
        limit,
    ) -> None:
        self._operations.set_daily_withdraw_limit(
            self._repo, account_id, limit
        )

    def accrue_interest(
        self, account_id: str, rate
    ) -> Transaction:
        return self._operations.accrue_interest(
            self._repo, self._ledger, account_id, rate
        )

    def statement(self, account_id: str) -> dict:
        return self._operations.statement(self._repo, self._ledger, account_id)

    def total_assets(self) -> Decimal:
        return self._operations.total_assets(self._repo)

    def close_account(self, account_id: str) -> None:
        self._operations.close_account(
            self._repo, self._ledger, account_id
        )
