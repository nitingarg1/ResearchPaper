from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime

from ._account import Account
from ._transaction import Transaction
from ._exceptions import (
    AccountNotFoundError,
    AccountClosedError,
    InsufficientFundsError,
    InvalidAmountError,
    InvalidAccountKindError,
    DailyWithdrawLimitExceededError,
    TransferToSameAccountError,
    AccountNotSavingsError,
    AccountBalanceNotZeroError,
    IdempotencyKeyMismatchError,
)

MONEY = Decimal("0.01")

VALID_KINDS = frozenset({"checking", "savings"})


class Bank:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._transactions: list[Transaction] = []
        self._idempotency: dict[str, tuple[str, str, Decimal]] = {}

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_account(self, account_id: str) -> Account:
        try:
            return self._accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(f"Account {account_id!r} not found")

    def _get_open_account(self, account_id: str) -> Account:
        acct = self._get_account(account_id)
        if not acct.is_open:
            raise AccountClosedError(f"Account {account_id!r} is closed")
        return acct

    def _validate_positive_amount(self, amount: Decimal) -> None:
        if amount <= Decimal("0"):
            raise InvalidAmountError(f"Amount must be positive, got {amount}")

    def _record(self, txn: Transaction) -> None:
        self._transactions.append(txn)

    def _now(self) -> datetime:
        return datetime.now()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> str:
        owner = owner.strip()
        if not owner:
            raise ValueError("Owner must be a non-empty string")

        if kind not in VALID_KINDS:
            raise InvalidAccountKindError(
                f"Invalid account kind {kind!r}; must be 'checking' or 'savings'"
            )

        acct = Account(owner=owner, kind=kind)
        self._accounts[acct.account_id] = acct
        return acct.account_id

    def deposit(self, account_id: str, amount: Decimal) -> None:
        amount = Decimal(amount).quantize(MONEY, rounding=ROUND_HALF_UP)
        self._validate_positive_amount(amount)
        acct = self._get_open_account(account_id)

        acct.balance += amount
        self._record(
            Transaction.new(
                account_id=account_id,
                type_="deposit",
                amount=amount,
                description=f"Deposit of {amount}",
                timestamp=self._now(),
            )
        )

    def withdraw(self, account_id: str, amount: Decimal) -> None:
        amount = Decimal(amount).quantize(MONEY, rounding=ROUND_HALF_UP)
        self._validate_positive_amount(amount)
        acct = self._get_open_account(account_id)

        acct.check_daily_withdraw_limit(amount)

        if acct.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={acct.balance}, "
                f"withdrawal={amount}"
            )

        acct.balance -= amount
        acct.reset_daily_withdraw_if_needed()
        acct.withdrawn_today += amount

        self._record(
            Transaction.new(
                account_id=account_id,
                type_="withdrawal",
                amount=amount,
                description=f"Withdrawal of {amount}",
                timestamp=self._now(),
            )
        )

    def balance(self, account_id: str) -> Decimal:
        acct = self._get_account(account_id)
        return acct.balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: Decimal,
        idempotency_key: str | None = None,
    ) -> None:
        amount = Decimal(amount).quantize(MONEY, rounding=ROUND_HALF_UP)
        self._validate_positive_amount(amount)

        if from_id == to_id:
            raise TransferToSameAccountError(
                "Cannot transfer to the same account"
            )

        # --- idempotency check (must happen before any mutation) ---
        if idempotency_key is not None:
            existing = self._idempotency.get(idempotency_key)
            if existing is not None:
                expected = (from_id, to_id, amount)
                if existing != expected:
                    raise IdempotencyKeyMismatchError(
                        f"Idempotency key {idempotency_key!r} was previously "
                        f"used with different parameters "
                        f"(was {existing}, got {expected})"
                    )
                return

        src = self._get_open_account(from_id)
        dst = self._get_open_account(to_id)

        src.check_daily_withdraw_limit(amount)

        if src.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds in source account {from_id!r}: "
                f"balance={src.balance}, transfer={amount}"
            )

        now = self._now()

        src.balance -= amount
        src.reset_daily_withdraw_if_needed()
        src.withdrawn_today += amount
        dst.balance += amount

        txn_out = Transaction.new(
            account_id=from_id,
            type_="transfer_out",
            amount=amount,
            description=f"Transfer of {amount} to account {to_id}",
            related_account_id=to_id,
            idempotency_key=idempotency_key,
            timestamp=now,
        )
        txn_in = Transaction.new(
            account_id=to_id,
            type_="transfer_in",
            amount=amount,
            description=f"Transfer of {amount} from account {from_id}",
            related_account_id=from_id,
            idempotency_key=idempotency_key,
            timestamp=now,
        )

        self._record(txn_out)
        self._record(txn_in)

        if idempotency_key is not None:
            self._idempotency[idempotency_key] = (from_id, to_id, amount)

    def history(self, account_id: str) -> list[Transaction]:
        self._get_account(account_id)
        return sorted(
            (t for t in self._transactions if t.account_id == account_id),
            key=lambda t: t.timestamp,
        )

    def set_daily_withdraw_limit(
        self, account_id: str, limit: Decimal | None
    ) -> None:
        acct = self._get_open_account(account_id)

        if limit is not None:
            limit = Decimal(limit).quantize(MONEY, rounding=ROUND_HALF_UP)
            if limit < Decimal("0"):
                raise InvalidAmountError(
                    f"Daily withdraw limit cannot be negative, got {limit}"
                )

        acct.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate: Decimal) -> None:
        rate = Decimal(rate)
        if rate < Decimal("0"):
            raise InvalidAmountError(
                f"Interest rate cannot be negative, got {rate}"
            )

        acct = self._get_open_account(account_id)

        if acct.kind != "savings":
            raise AccountNotSavingsError(
                f"Account {account_id!r} is a {acct.kind} account; "
                f"interest can only be accrued on savings accounts"
            )

        interest = (rate * acct.balance).quantize(MONEY, rounding=ROUND_HALF_UP)

        acct.balance += interest

        self._record(
            Transaction.new(
                account_id=account_id,
                type_="interest",
                amount=interest,
                description=f"Interest accrued at rate {rate}",
                timestamp=self._now(),
            )
        )

    def statement(self, account_id: str) -> dict:
        acct = self._get_account(account_id)
        txns = self.history(account_id)
        return {
            "opening": Decimal("0.00"),
            "closing": acct.balance,
            "transactions": txns,
        }

    def total_assets(self) -> Decimal:
        return sum(
            (acct.balance for acct in self._accounts.values() if acct.is_open),
            Decimal("0.00"),
        )

    def close_account(self, account_id: str) -> None:
        acct = self._get_open_account(account_id)

        if acct.balance != Decimal("0"):
            raise AccountBalanceNotZeroError(
                f"Cannot close account {account_id!r}: "
                f"balance is {acct.balance}, must be 0"
            )

        acct.is_open = False
        acct.closed_at = self._now()

        self._record(
            Transaction.new(
                account_id=account_id,
                type_="closure",
                amount=Decimal("0.00"),
                description=f"Account closed",
                timestamp=acct.closed_at,
            )
        )
