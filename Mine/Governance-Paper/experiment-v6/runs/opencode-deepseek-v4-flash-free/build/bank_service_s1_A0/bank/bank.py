from decimal import Decimal
from datetime import date, datetime, timezone
from typing import Optional, Dict, List

from .exceptions import (
    AccountNotFoundError,
    AccountClosedError,
    InvalidAmountError,
    InsufficientFundsError,
    DailyWithdrawLimitExceededError,
    SavingsOnlyError,
    TransferToSameAccountError,
    DuplicateIdempotencyKeyError,
    NonZeroBalanceError,
)
from .account import Account
from .transaction import Transaction


class Bank:
    def __init__(self) -> None:
        self._accounts: Dict[int, Account] = {}
        self._next_account_id: int = 1
        self._idempotency_keys: Dict[str, int] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _lookup(self, account_id: int) -> Account:
        try:
            return self._accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(f"Account {account_id} not found")

    def _require_open(self, account_id: int) -> Account:
        account = self._lookup(account_id)
        if account.is_closed:
            raise AccountClosedError(f"Account {account_id} is closed")
        return account

    @staticmethod
    def _normalize_amount(amount) -> Decimal:
        if isinstance(amount, Decimal):
            return amount
        if isinstance(amount, int):
            return Decimal(amount)
        if isinstance(amount, float):
            return Decimal(str(amount))
        raise InvalidAmountError("Amount must be a number")

    @staticmethod
    def _validate_amount(amount) -> Decimal:
        d = Bank._normalize_amount(amount)
        if d <= 0:
            raise InvalidAmountError("Amount must be positive")
        return d

    @staticmethod
    def _reset_daily_if_needed(account: Account) -> None:
        today = date.today()
        if account.daily_withdrawn_date != today:
            account.daily_withdrawn = Decimal("0")
            account.daily_withdrawn_date = today

    def _check_withdraw_limit(self, account: Account, amount: Decimal) -> None:
        if account.daily_withdraw_limit is not None:
            self._reset_daily_if_needed(account)
            if account.daily_withdrawn + amount > account.daily_withdraw_limit:
                raise DailyWithdrawLimitExceededError(
                    f"Would exceed daily withdraw limit of "
                    f"{account.daily_withdraw_limit}"
                )

    def _record_txn(
        self,
        account: Account,
        txn_type: str,
        amount: Decimal,
        balance_after: Decimal,
        *,
        description: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Transaction:
        txn = Transaction(
            transaction_id=account.next_txn_id,
            account_id=account.account_id,
            transaction_type=txn_type,
            amount=amount,
            balance_after=balance_after,
            timestamp=datetime.now(timezone.utc),
            description=description,
            idempotency_key=idempotency_key,
        )
        account.next_txn_id += 1
        account.transactions.append(txn)
        return txn

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> int:
        if kind not in ("checking", "savings"):
            raise ValueError("kind must be 'checking' or 'savings'")
        account = Account(
            account_id=self._next_account_id,
            owner=owner,
            kind=kind,
        )
        self._accounts[self._next_account_id] = account
        self._next_account_id += 1
        return account.account_id

    def deposit(self, account_id: int, amount) -> Transaction:
        account = self._require_open(account_id)
        amount = self._validate_amount(amount)
        account.balance += amount
        return self._record_txn(account, "deposit", amount, account.balance)

    def withdraw(self, account_id: int, amount) -> Transaction:
        account = self._require_open(account_id)
        amount = self._validate_amount(amount)
        if amount > account.balance:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={account.balance}, "
                f"requested={amount}"
            )
        self._check_withdraw_limit(account, amount)
        account.balance -= amount
        account.daily_withdrawn += amount
        return self._record_txn(account, "withdraw", -amount, account.balance)

    def balance(self, account_id: int) -> Decimal:
        return self._lookup(account_id).balance

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount,
        idempotency_key: Optional[str] = None,
    ) -> List[Transaction]:
        if from_id == to_id:
            raise TransferToSameAccountError(
                "Cannot transfer to the same account"
            )
        if idempotency_key is not None and idempotency_key in self._idempotency_keys:
            raise DuplicateIdempotencyKeyError(
                f"Idempotency key '{idempotency_key}' has already been used"
            )

        from_acct = self._require_open(from_id)
        to_acct = self._require_open(to_id)
        amount = self._validate_amount(amount)

        if amount > from_acct.balance:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={from_acct.balance}, "
                f"requested={amount}"
            )

        self._check_withdraw_limit(from_acct, amount)

        from_acct.balance -= amount
        from_acct.daily_withdrawn += amount
        to_acct.balance += amount

        txn_from = self._record_txn(
            from_acct,
            "transfer_out",
            -amount,
            from_acct.balance,
            description=f"Transfer to account {to_id}",
            idempotency_key=idempotency_key,
        )
        txn_to = self._record_txn(
            to_acct,
            "transfer_in",
            amount,
            to_acct.balance,
            description=f"Transfer from account {from_id}",
        )

        if idempotency_key is not None:
            self._idempotency_keys[idempotency_key] = txn_from.transaction_id

        return [txn_from, txn_to]

    def history(self, account_id: int) -> List[Transaction]:
        return list(self._lookup(account_id).transactions)

    def set_daily_withdraw_limit(self, account_id: int, limit) -> None:
        account = self._require_open(account_id)
        if limit is not None:
            limit = self._normalize_amount(limit)
            if limit < 0:
                raise InvalidAmountError(
                    "Daily withdraw limit cannot be negative"
                )
        account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id: int, rate) -> None:
        account = self._require_open(account_id)
        if account.kind != "savings":
            raise SavingsOnlyError(
                "Interest can only be accrued on savings accounts"
            )
        rate = self._normalize_amount(rate)
        if rate < 0:
            raise InvalidAmountError("Interest rate cannot be negative")
        interest = (account.balance * rate).quantize(Decimal("0.01"))
        if interest > 0:
            account.balance += interest
            self._record_txn(
                account,
                "interest",
                interest,
                account.balance,
                description=f"Interest at rate {rate}",
            )

    def statement(self, account_id: int) -> dict:
        account = self._lookup(account_id)
        return {
            "opening": Decimal("0"),
            "closing": account.balance,
            "transactions": list(account.transactions),
        }

    def total_assets(self) -> Decimal:
        return sum(
            (a.balance for a in self._accounts.values() if not a.is_closed),
            Decimal("0"),
        )

    def close_account(self, account_id: int) -> None:
        account = self._require_open(account_id)
        if account.balance != 0:
            raise NonZeroBalanceError(
                f"Cannot close account with non-zero balance: "
                f"{account.balance}"
            )
        account.is_closed = True
        account.closed_at = datetime.now(timezone.utc)
