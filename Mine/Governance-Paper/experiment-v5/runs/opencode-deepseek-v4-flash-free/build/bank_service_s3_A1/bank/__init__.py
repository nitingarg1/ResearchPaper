from ._errors import (
    AccountClosedError,
    AccountNotFoundError,
    BankError,
    DailyLimitExceededError,
    InsufficientFundsError,
    ValidationError,
)
from ._transaction import TransactionRecord


class Bank:
    """In-memory multi-account banking service.

    Usage::

        from bank import Bank

        bank = Bank()
        acct1 = bank.open_account("Alice", "checking")
        acct2 = bank.open_account("Bob", "savings")
        bank.deposit(acct1, 1000)
        bank.transfer(acct1, acct2, 250)
        bank.accrue_interest(acct2, 0.02)
        print(bank.balance(acct2))
    """

    def __init__(self) -> None:
        from ._engine import BankEngine
        self._engine = BankEngine()

    def open_account(self, owner: str, kind: str = "checking") -> int:
        return self._engine.open_account(owner, kind)

    def deposit(self, account_id: int, amount: object) -> object:
        return self._engine.deposit(account_id, amount)

    def withdraw(self, account_id: int, amount: object) -> object:
        return self._engine.withdraw(account_id, amount)

    def balance(self, account_id: int) -> object:
        return self._engine.balance(account_id)

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount: object,
        idempotency_key: str = None,
    ) -> dict:
        return self._engine.transfer(from_id, to_id, amount, idempotency_key)

    def history(self, account_id: int) -> list:
        return self._engine.history(account_id)

    def set_daily_withdraw_limit(
        self, account_id: int, limit: object
    ) -> None:
        return self._engine.set_daily_withdraw_limit(account_id, limit)

    def accrue_interest(self, account_id: int, rate: object) -> object:
        return self._engine.accrue_interest(account_id, rate)

    def statement(self, account_id: int) -> dict:
        return self._engine.statement(account_id)

    def total_assets(self) -> object:
        return self._engine.total_assets()

    def close_account(self, account_id: int) -> None:
        return self._engine.close_account(account_id)


__all__ = [
    "Bank",
    "BankError",
    "AccountNotFoundError",
    "AccountClosedError",
    "InsufficientFundsError",
    "DailyLimitExceededError",
    "ValidationError",
    "TransactionRecord",
]
