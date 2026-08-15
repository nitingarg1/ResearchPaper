from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional

from .account import Account
from .exceptions import (
    AccountClosedError,
    AccountNotEmptyError,
    AccountNotFoundError,
    DailyWithdrawLimitExceededError,
    IdempotencyConflictError,
    InsufficientFundsError,
    InterestNotAllowedError,
    InvalidAccountKindError,
    InvalidAmountError,
)
from .transaction import Transaction


class Bank:
    def __init__(self) -> None:
        self._accounts: Dict[str, Account] = {}
        self._idempotency_store: Dict[str, dict] = {}
        self._next_id: int = 1

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _next_account_id(self) -> str:
        n = self._next_id
        self._next_id += 1
        return f"acc_{n:04d}"

    @staticmethod
    def _to_decimal(value: object) -> Decimal:
        if isinstance(value, Decimal):
            return value
        if isinstance(value, int):
            return Decimal(value)
        if isinstance(value, float):
            return Decimal(str(value))
        if isinstance(value, str):
            return Decimal(value)
        raise TypeError(f"Cannot convert {type(value).__name__} to Decimal")

    def _get_account(self, account_id: str) -> Account:
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(account_id)
        return account

    @staticmethod
    def _validate_amount(amount: object) -> Decimal:
        d = Bank._to_decimal(amount)
        if d <= Decimal("0"):
            raise InvalidAmountError(amount)
        return d

    def _check_open(self, account: Account) -> None:
        if not account.is_open:
            raise AccountClosedError(account.account_id)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> str:
        if kind not in ("checking", "savings"):
            raise InvalidAccountKindError(kind)
        account_id = self._next_account_id()
        account = Account(account_id=account_id, owner=owner, kind=kind)
        self._accounts[account_id] = account
        return account_id

    def deposit(self, account_id: str, amount: object) -> Transaction:
        d = self._validate_amount(amount)
        account = self._get_account(account_id)
        self._check_open(account)

        balance_before = account.balance
        account.balance += d
        tx = Transaction(
            account_id=account_id,
            transaction_type="deposit",
            amount=d,
            balance_before=balance_before,
            balance_after=account.balance,
            timestamp=datetime.now(),
        )
        account.transactions.append(tx)
        return tx

    def withdraw(self, account_id: str, amount: object) -> Transaction:
        d = self._validate_amount(amount)
        account = self._get_account(account_id)
        self._check_open(account)

        account.reset_daily_if_needed()

        if account.daily_withdraw_limit is not None:
            projected = account.daily_withdrawn_today + d
            if projected > account.daily_withdraw_limit:
                raise DailyWithdrawLimitExceededError(
                    account_id, account.daily_withdraw_limit, projected
                )

        if account.balance < d:
            raise InsufficientFundsError(account_id, account.balance, d)

        balance_before = account.balance
        account.balance -= d
        account.daily_withdrawn_today += d

        tx = Transaction(
            account_id=account_id,
            transaction_type="withdraw",
            amount=d,
            balance_before=balance_before,
            balance_after=account.balance,
            timestamp=datetime.now(),
        )
        account.transactions.append(tx)
        return tx

    def balance(self, account_id: str) -> Decimal:
        account = self._get_account(account_id)
        return account.balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: object,
        idempotency_key: Optional[str] = None,
    ) -> List[Transaction]:
        d = self._validate_amount(amount)
        from_acct = self._get_account(from_id)
        to_acct = self._get_account(to_id)
        self._check_open(from_acct)
        self._check_open(to_acct)

        if idempotency_key is not None:
            if idempotency_key in self._idempotency_store:
                stored = self._idempotency_store[idempotency_key]
                if (
                    stored["from_id"] == from_id
                    and stored["to_id"] == to_id
                    and stored["amount"] == d
                ):
                    return stored["result"]
                raise IdempotencyConflictError(idempotency_key)

        from_acct.reset_daily_if_needed()

        if from_acct.daily_withdraw_limit is not None:
            projected = from_acct.daily_withdrawn_today + d
            if projected > from_acct.daily_withdraw_limit:
                raise DailyWithdrawLimitExceededError(
                    from_id, from_acct.daily_withdraw_limit, projected
                )

        if from_acct.balance < d:
            raise InsufficientFundsError(from_id, from_acct.balance, d)

        now = datetime.now()

        from_balance_before = from_acct.balance
        to_balance_before = to_acct.balance

        from_acct.balance -= d
        to_acct.balance += d
        from_acct.daily_withdrawn_today += d

        from_tx = Transaction(
            account_id=from_id,
            transaction_type="transfer_out",
            amount=d,
            balance_before=from_balance_before,
            balance_after=from_acct.balance,
            timestamp=now,
            description=f"Transfer to {to_id}",
            idempotency_key=idempotency_key,
        )
        to_tx = Transaction(
            account_id=to_id,
            transaction_type="transfer_in",
            amount=d,
            balance_before=to_balance_before,
            balance_after=to_acct.balance,
            timestamp=now,
            description=f"Transfer from {from_id}",
            idempotency_key=idempotency_key,
        )

        from_acct.transactions.append(from_tx)
        to_acct.transactions.append(to_tx)

        result = [from_tx, to_tx]

        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = {
                "from_id": from_id,
                "to_id": to_id,
                "amount": d,
                "result": result,
            }

        return result

    def history(self, account_id: str) -> List[Transaction]:
        account = self._get_account(account_id)
        return list(account.transactions)

    def set_daily_withdraw_limit(self, account_id: str, limit: object) -> None:
        d = self._validate_amount(limit)
        account = self._get_account(account_id)
        account.daily_withdraw_limit = d

    def accrue_interest(self, account_id: str, rate: object) -> Transaction:
        r = self._to_decimal(rate)
        if r < Decimal("0"):
            raise InvalidAmountError(rate)

        account = self._get_account(account_id)
        self._check_open(account)

        if account.kind != "savings":
            raise InterestNotAllowedError(account_id, account.kind)

        interest = (account.balance * r).quantize(Decimal("0.01"))
        balance_before = account.balance
        account.balance += interest

        tx = Transaction(
            account_id=account_id,
            transaction_type="interest",
            amount=interest,
            balance_before=balance_before,
            balance_after=account.balance,
            timestamp=datetime.now(),
            description=f"Interest accrued at rate {r}",
        )
        account.transactions.append(tx)
        return tx

    def statement(self, account_id: str) -> dict:
        account = self._get_account(account_id)
        opening = Decimal("0")
        if account.transactions:
            opening = account.transactions[0].balance_before
        return {
            "opening": opening,
            "closing": account.balance,
            "transactions": list(account.transactions),
        }

    def total_assets(self) -> Decimal:
        return sum(
            (acct.balance for acct in self._accounts.values() if acct.is_open),
            Decimal("0"),
        )

    def close_account(self, account_id: str) -> None:
        account = self._get_account(account_id)
        if account.balance != Decimal("0"):
            raise AccountNotEmptyError(account_id, account.balance)
        account.close()
