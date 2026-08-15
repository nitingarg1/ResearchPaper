from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, date
from uuid import uuid4
from typing import Optional, Union

from .models import Account, Transaction
from .exceptions import (
    AccountNotFoundError,
    AccountClosedError,
    InvalidAmountError,
    InsufficientFundsError,
    DailyLimitExceededError,
    InvalidAccountTypeError,
    SameAccountTransferError,
    InvalidOperationError,
)

_MONEY = Decimal("0.01")


def _to_money(value: Union[Decimal, int, float, str]) -> Decimal:
    if isinstance(value, float):
        value = str(value)
    return Decimal(str(value)).quantize(_MONEY, rounding=ROUND_HALF_UP)


class Bank:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._transactions: dict[str, list[Transaction]] = {}
        self._idempotency: dict[str, tuple[Transaction, ...]] = {}
        self._next_id: int = 1

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _next_account_id(self) -> str:
        aid = str(self._next_id)
        self._next_id += 1
        return aid

    def _get_account(self, account_id: str) -> Account:
        try:
            return self._accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(f"Account {account_id!r} not found")

    def _check_not_closed(self, account: Account) -> None:
        if account.is_closed:
            raise AccountClosedError(f"Account {account.id!r} is closed")

    def _reset_daily_if_needed(self, account: Account) -> None:
        today = date.today()
        if account.last_reset_date != today:
            account.today_withdrawn = Decimal("0")
            account.last_reset_date = today

    def _enforce_daily_limit(self, account: Account, amount: Decimal) -> None:
        self._reset_daily_if_needed(account)
        if account.daily_withdraw_limit is not None:
            projected = account.today_withdrawn + amount
            if projected > account.daily_withdraw_limit:
                raise DailyLimitExceededError(
                    f"Withdrawing {amount} would exceed daily limit of "
                    f"{account.daily_withdraw_limit} (already withdrawn "
                    f"{account.today_withdrawn} today)"
                )

    def _record_tx(
        self,
        account_id: str,
        tx_type: str,
        amount: Decimal,
        balance_after: Decimal,
        counterparty: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Transaction:
        tx = Transaction(
            id=str(uuid4()),
            account_id=account_id,
            type=tx_type,
            amount=amount,
            timestamp=datetime.utcnow(),
            balance_after=balance_after,
            counterparty=counterparty,
            idempotency_key=idempotency_key,
        )
        self._transactions.setdefault(account_id, []).append(tx)
        return tx

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> str:
        if kind not in ("checking", "savings"):
            raise InvalidAccountTypeError(
                f"Account kind must be 'checking' or 'savings', got {kind!r}"
            )
        account_id = self._next_account_id()
        self._accounts[account_id] = Account(id=account_id, owner=owner, kind=kind)
        self._transactions[account_id] = []
        return account_id

    def deposit(
        self, account_id: str, amount: Union[Decimal, int, float, str]
    ) -> None:
        amount = _to_money(amount)
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive")
        account = self._get_account(account_id)
        self._check_not_closed(account)
        account.balance += amount
        self._record_tx(account_id, "deposit", amount, account.balance)

    def withdraw(
        self, account_id: str, amount: Union[Decimal, int, float, str]
    ) -> None:
        amount = _to_money(amount)
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive")
        account = self._get_account(account_id)
        self._check_not_closed(account)
        if amount > account.balance:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={account.balance}, "
                f"withdrawal={amount}"
            )
        self._enforce_daily_limit(account, amount)
        account.balance -= amount
        account.today_withdrawn += amount
        self._record_tx(account_id, "withdraw", amount, account.balance)

    def balance(self, account_id: str) -> Decimal:
        return self._get_account(account_id).balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: Union[Decimal, int, float, str],
        idempotency_key: Optional[str] = None,
    ) -> None:
        amount = _to_money(amount)
        if amount <= 0:
            raise InvalidAmountError("Transfer amount must be positive")
        if from_id == to_id:
            raise SameAccountTransferError("Cannot transfer to the same account")

        if idempotency_key is not None and idempotency_key in self._idempotency:
            return

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)
        self._check_not_closed(from_account)
        self._check_not_closed(to_account)

        if amount > from_account.balance:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={from_account.balance}, "
                f"transfer={amount}"
            )
        self._enforce_daily_limit(from_account, amount)

        from_account.balance -= amount
        from_account.today_withdrawn += amount
        to_account.balance += amount

        tx_from = self._record_tx(
            from_id,
            "transfer_out",
            amount,
            from_account.balance,
            counterparty=to_id,
            idempotency_key=idempotency_key,
        )
        tx_to = self._record_tx(
            to_id,
            "transfer_in",
            amount,
            to_account.balance,
            counterparty=from_id,
            idempotency_key=idempotency_key,
        )

        if idempotency_key is not None:
            self._idempotency[idempotency_key] = (tx_from, tx_to)

    def history(self, account_id: str) -> list[Transaction]:
        self._get_account(account_id)
        return list(self._transactions.get(account_id, []))

    def set_daily_withdraw_limit(
        self, account_id: str, limit: Union[Decimal, int, float, str, None]
    ) -> None:
        account = self._get_account(account_id)
        self._check_not_closed(account)
        if limit is None:
            account.daily_withdraw_limit = None
        else:
            limit = _to_money(limit)
            if limit < 0:
                raise InvalidAmountError(
                    "Daily withdraw limit cannot be negative"
                )
            account.daily_withdraw_limit = limit

    def accrue_interest(
        self, account_id: str, rate: Union[Decimal, int, float, str]
    ) -> None:
        rate = Decimal(str(rate))
        account = self._get_account(account_id)
        self._check_not_closed(account)
        if account.kind != "savings":
            raise InvalidOperationError(
                "Interest can only be accrued on savings accounts"
            )
        if rate <= 0:
            raise InvalidAmountError("Interest rate must be positive")
        interest = (account.balance * rate).quantize(
            _MONEY, rounding=ROUND_HALF_UP
        )
        account.balance += interest
        self._record_tx(account_id, "interest", interest, account.balance)

    def statement(self, account_id: str) -> dict:
        account = self._get_account(account_id)
        txs = self._transactions.get(account_id, [])
        if txs:
            opening = txs[0].balance_after - txs[0].amount
        else:
            opening = Decimal("0")
        return {
            "opening": opening,
            "closing": account.balance,
            "transactions": list(txs),
        }

    def total_assets(self) -> Decimal:
        return sum(
            (a.balance for a in self._accounts.values()),
            Decimal("0"),
        )

    def close_account(self, account_id: str) -> None:
        account = self._get_account(account_id)
        self._check_not_closed(account)
        if account.balance != 0:
            raise InvalidOperationError(
                f"Cannot close account with non-zero balance: "
                f"{account.balance}"
            )
        account.is_closed = True
        account.closed_at = datetime.utcnow()
