from decimal import Decimal, ROUND_HALF_EVEN
from datetime import datetime, date
from typing import Optional, List, Dict, Any

from .models import Account, Transaction
from .exceptions import (
    AccountNotFoundError,
    AccountClosedError,
    InvalidAmountError,
    InsufficientFundsError,
    DailyWithdrawLimitExceededError,
    InvalidAccountKindError,
    SavingsOnlyError,
    SameAccountTransferError,
    BalanceNotZeroError,
)


class Bank:
    """In-memory multi-account banking service.

    Usage::

        from bank import Bank

        bank = Bank()
        acct = bank.open_account("Alice", "checking")
        bank.deposit(acct, 100)
        bank.withdraw(acct, 30)
        print(bank.balance(acct))           # 70
        print(bank.total_assets())           # 70
    """

    def __init__(self):
        self._accounts: Dict[str, Account] = {}
        self._transactions: List[Transaction] = []
        self._idempotency_store: Dict[str, Any] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> str:
        if not owner or not owner.strip():
            raise InvalidAmountError("Owner name must be a non-empty string")
        if kind not in ("checking", "savings"):
            raise InvalidAccountKindError(kind)

        account = Account(owner=owner.strip(), kind=kind)
        self._accounts[account.account_id] = account

        self._record_transaction(
            account_id=account.account_id,
            type="account_opened",
            amount=Decimal("0"),
            description=f"Account opened for {owner.strip()} as {kind}",
        )
        return account.account_id

    def deposit(self, account_id: str, amount) -> Transaction:
        account = self._get_account(account_id)
        self._ensure_open(account)

        amount = self._to_amount(amount)
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive")
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        balance_before = account.balance
        account.balance += amount

        return self._record_transaction(
            account_id=account_id,
            type="deposit",
            amount=amount,
            balance_before=balance_before,
            balance_after=account.balance,
            description=f"Deposit of {amount}",
        )

    def withdraw(self, account_id: str, amount) -> Transaction:
        account = self._get_account(account_id)
        self._ensure_open(account)

        amount = self._to_amount(amount)
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive")
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        if amount > account.balance:
            raise InsufficientFundsError(account_id, account.balance, amount)

        self._check_daily_withdraw_limit(account, amount)

        balance_before = account.balance
        account.balance -= amount
        self._update_daily_withdraw(account, amount)

        return self._record_transaction(
            account_id=account_id,
            type="withdrawal",
            amount=amount,
            balance_before=balance_before,
            balance_after=account.balance,
            description=f"Withdrawal of {amount}",
        )

    def balance(self, account_id: str) -> Decimal:
        account = self._get_account(account_id)
        return account.balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        if idempotency_key is not None:
            existing = self._idempotency_store.get(idempotency_key)
            if existing is not None:
                return existing

        if from_id == to_id:
            raise SameAccountTransferError()

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)
        self._ensure_open(from_account)
        self._ensure_open(to_account)

        amount = self._to_amount(amount)
        if amount <= 0:
            raise InvalidAmountError("Transfer amount must be positive")
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        if amount > from_account.balance:
            raise InsufficientFundsError(from_id, from_account.balance, amount)

        self._check_daily_withdraw_limit(from_account, amount)

        from_balance_before = from_account.balance
        to_balance_before = to_account.balance

        from_account.balance -= amount
        to_account.balance += amount
        self._update_daily_withdraw(from_account, amount)

        withdrawal_txn = self._record_transaction(
            account_id=from_id,
            type="transfer_out",
            amount=amount,
            balance_before=from_balance_before,
            balance_after=from_account.balance,
            description=f"Transfer of {amount} to account {to_id}",
            idempotency_key=idempotency_key,
        )

        deposit_txn = self._record_transaction(
            account_id=to_id,
            type="transfer_in",
            amount=amount,
            balance_before=to_balance_before,
            balance_after=to_account.balance,
            description=f"Transfer of {amount} from account {from_id}",
            idempotency_key=idempotency_key,
        )

        result = {"withdrawal": withdrawal_txn, "deposit": deposit_txn}

        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = result

        return result

    def history(self, account_id: str) -> List[Transaction]:
        self._get_account(account_id)
        return [t for t in self._transactions if t.account_id == account_id]

    def set_daily_withdraw_limit(self, account_id: str, limit) -> None:
        account = self._get_account(account_id)
        if limit is not None:
            limit = self._to_amount(limit)
            if limit < 0:
                raise InvalidAmountError(
                    "Daily withdrawal limit must be non-negative"
                )
            limit = limit.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate) -> None:
        account = self._get_account(account_id)
        self._ensure_open(account)

        if account.kind != "savings":
            raise SavingsOnlyError("Interest accrual")

        rate = self._to_amount(rate)
        if rate < 0:
            raise InvalidAmountError("Interest rate must be non-negative")

        interest = (account.balance * rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN
        )
        if interest == 0:
            return

        balance_before = account.balance
        account.balance += interest

        self._record_transaction(
            account_id=account_id,
            type="interest",
            amount=interest,
            balance_before=balance_before,
            balance_after=account.balance,
            description=f"Interest accrued at rate {rate}",
        )

    def statement(self, account_id: str) -> Dict[str, Any]:
        account = self._get_account(account_id)
        return {
            "opening": Decimal("0"),
            "closing": account.balance,
            "transactions": self.history(account_id),
        }

    def total_assets(self) -> Decimal:
        return sum(
            (a.balance for a in self._accounts.values() if not a.closed),
            Decimal("0"),
        )

    def close_account(self, account_id: str) -> None:
        account = self._get_account(account_id)
        if account.closed:
            raise AccountClosedError(account_id)
        if account.balance != 0:
            raise BalanceNotZeroError(account_id, account.balance)

        account.closed = True

        self._record_transaction(
            account_id=account_id,
            type="account_closed",
            amount=Decimal("0"),
            balance_before=account.balance,
            balance_after=account.balance,
            description="Account closed",
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _to_amount(value) -> Decimal:
        if isinstance(value, Decimal):
            if not value.is_finite():
                raise InvalidAmountError("Amount must be a finite number")
            return value
        try:
            d = Decimal(str(value))
        except Exception as exc:
            raise InvalidAmountError(
                f"Cannot convert {value!r} to a valid amount"
            ) from exc
        if not d.is_finite():
            raise InvalidAmountError("Amount must be a finite number")
        return d

    def _get_account(self, account_id: str) -> Account:
        if account_id not in self._accounts:
            raise AccountNotFoundError(account_id)
        return self._accounts[account_id]

    @staticmethod
    def _ensure_open(account: Account) -> None:
        if account.closed:
            raise AccountClosedError(account.account_id)

    def _check_daily_withdraw_limit(
        self, account: Account, amount: Decimal
    ) -> None:
        if account.daily_withdraw_limit is None:
            return

        today = date.today().isoformat()
        if account.daily_withdraw_date != today:
            account.daily_withdrawn_today = Decimal("0")
            account.daily_withdraw_date = today

        new_total = account.daily_withdrawn_today + amount
        if new_total > account.daily_withdraw_limit:
            raise DailyWithdrawLimitExceededError(
                account.account_id, account.daily_withdraw_limit, amount
            )

    def _update_daily_withdraw(
        self, account: Account, amount: Decimal
    ) -> None:
        today = date.today().isoformat()
        if account.daily_withdraw_date != today:
            account.daily_withdrawn_today = Decimal("0")
            account.daily_withdraw_date = today
        account.daily_withdrawn_today += amount

    def _record_transaction(
        self,
        account_id: str,
        type: str,
        amount: Decimal,
        balance_before: Optional[Decimal] = None,
        balance_after: Optional[Decimal] = None,
        description: str = "",
        idempotency_key: Optional[str] = None,
    ) -> Transaction:
        if balance_before is None:
            balance_before = (
                self._accounts[account_id].balance
                if account_id in self._accounts
                else Decimal("0")
            )
        if balance_after is None:
            balance_after = (
                self._accounts[account_id].balance
                if account_id in self._accounts
                else Decimal("0")
            )

        txn = Transaction(
            account_id=account_id,
            type=type,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            description=description,
            idempotency_key=idempotency_key,
        )
        self._transactions.append(txn)
        return txn
