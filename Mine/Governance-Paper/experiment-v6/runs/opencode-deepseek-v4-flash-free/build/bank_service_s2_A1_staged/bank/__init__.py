from decimal import Decimal
from typing import Optional
from .engine import Engine
from .audit import Audit
from .limits import Limits
from .interest import Interest
from .transfers import Transfers
from .close import Close
from .statements import Statements


class Bank:
    def __init__(self):
        self._engine = Engine()
        self._audit = Audit()
        self._limits = Limits(self._engine, self._audit)
        self._interest = Interest(self._engine, self._audit)
        self._transfers = Transfers(self._engine, self._audit, self._limits)
        self._close = Close(self._engine, self._audit)
        self._statements = Statements(self._engine, self._audit)
        self._engine.set_audit(self._audit)
        self._engine.set_limits(self._limits)

    def open_account(self, owner: str, kind: str = "checking") -> int:
        return self._engine.open_account(owner, kind)

    def deposit(self, account_id: int, amount) -> Decimal:
        return self._engine.deposit(account_id, amount)

    def withdraw(self, account_id: int, amount) -> Decimal:
        return self._engine.withdraw(account_id, amount)

    def balance(self, account_id: int) -> Decimal:
        return self._engine.balance(account_id)

    def close_account(self, account_id: int) -> None:
        self._close.close_account(account_id)

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount,
        idempotency_key: Optional[str] = None,
    ) -> None:
        self._transfers.transfer(from_id, to_id, amount, idempotency_key)

    def accrue_interest(self, account_id: int, rate) -> Decimal:
        return self._interest.accrue_interest(account_id, rate)

    def set_daily_withdraw_limit(
        self, account_id: int, limit
    ) -> None:
        self._limits.set_daily_withdraw_limit(account_id, limit)

    def history(self, account_id: int) -> list:
        return self._audit.history(account_id)

    def statement(self, account_id: int) -> dict:
        return self._statements.statement(account_id)

    def total_assets(self) -> Decimal:
        return self._engine.total_assets()
