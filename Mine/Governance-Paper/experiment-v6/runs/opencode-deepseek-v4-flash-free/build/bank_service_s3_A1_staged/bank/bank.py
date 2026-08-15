import datetime
import time
from dataclasses import replace
from decimal import Decimal, ROUND_DOWN
from typing import Optional

from .accounts import Account
from .transactions import Transaction
from .exceptions import (
    AccountClosedError,
    AccountNotFoundError,
    DailyWithdrawLimitExceededError,
    DuplicateTransferError,
    InsufficientFundsError,
    InvalidAccountKindError,
    InvalidAmountError,
    SameAccountTransferError,
)
from .validation import (
    normalize_amount,
    validate_account_kind,
    validate_nonempty_string,
    validate_nonnegative_amount,
    validate_numeric_type,
    validate_positive_amount,
)


class Bank:

    def __init__(self) -> None:
        self.accounts: dict[int, Account] = {}
        self.transactions: dict[int, list[Transaction]] = {}
        self._next_account_id: int = 1
        self._next_txn_id: int = 1
        self._idempotency_cache: dict[str, tuple] = {}

    def _next_txn(self) -> int:
        n = self._next_txn_id
        self._next_txn_id += 1
        return n

    def _get_account(self, account_id: int) -> Account:
        if account_id not in self.accounts:
            raise AccountNotFoundError(f"Account {account_id} not found")
        return self.accounts[account_id]

    def _update_account(self, account: Account, **kwargs) -> Account:
        new = replace(account, **kwargs)
        self.accounts[account.account_id] = new
        return new

    def _add_transaction(self, account_id: int, txn: Transaction) -> None:
        if account_id not in self.transactions:
            self.transactions[account_id] = []
        self.transactions[account_id].append(txn)

    def _get_effective_withdrawn_today(self, account: Account) -> Decimal:
        today = datetime.date.today().isoformat()
        if account.last_withdrawal_date != today:
            return Decimal("0.00")
        return account.withdrawn_today

    def _check_daily_limit(self, account: Account, amount: Decimal) -> None:
        if account.daily_withdraw_limit is None:
            return
        withdrawn = self._get_effective_withdrawn_today(account)
        if withdrawn + amount > account.daily_withdraw_limit:
            raise DailyWithdrawLimitExceededError(
                f"Withdrawal of {amount} would exceed daily limit of "
                f"{account.daily_withdraw_limit}"
            )

    def _update_withdrawn_today(self, account: Account, amount: Decimal) -> Account:
        today = datetime.date.today().isoformat()
        withdrawn = self._get_effective_withdrawn_today(account)
        return self._update_account(
            account,
            withdrawn_today=withdrawn + amount,
            last_withdrawal_date=today,
        )

    def open_account(self, owner: str, kind: str = "checking") -> int:
        if not isinstance(owner, str):
            raise TypeError(f"Expected str, got {type(owner).__name__}")
        owner = validate_nonempty_string(owner)
        validate_account_kind(kind)
        account_id = self._next_account_id
        self._next_account_id += 1
        now = time.time()
        account = Account(
            account_id=account_id,
            owner=owner,
            kind=kind,
            balance=Decimal("0.00"),
            created_at=now,
        )
        self.accounts[account_id] = account
        self.transactions[account_id] = []
        return account_id

    def deposit(self, account_id: int, amount: Decimal) -> Transaction:
        validate_numeric_type(amount)
        amount = validate_positive_amount(amount)
        account = self._get_account(account_id)
        if not account.open:
            raise AccountClosedError(f"Account {account_id} is closed")
        balance_before = account.balance
        balance_after = balance_before + amount
        self._update_account(account, balance=balance_after)
        txn = Transaction(
            txn_id=self._next_txn(),
            account_id=account_id,
            type="deposit",
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=time.time(),
            description=f"Deposit of {amount}",
        )
        self._add_transaction(account_id, txn)
        return txn

    def withdraw(self, account_id: int, amount: Decimal) -> Transaction:
        validate_numeric_type(amount)
        amount = validate_positive_amount(amount)
        account = self._get_account(account_id)
        if not account.open:
            raise AccountClosedError(f"Account {account_id} is closed")
        if account.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds: balance {account.balance} < {amount}"
            )
        self._check_daily_limit(account, amount)
        balance_before = account.balance
        balance_after = balance_before - amount
        account = self._update_account(account, balance=balance_after)
        self._update_withdrawn_today(account, amount)
        txn = Transaction(
            txn_id=self._next_txn(),
            account_id=account_id,
            type="withdraw",
            amount=-amount,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=time.time(),
            description=f"Withdrawal of {amount}",
        )
        self._add_transaction(account_id, txn)
        return txn

    def balance(self, account_id: int) -> Decimal:
        account = self._get_account(account_id)
        return account.balance

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount: Decimal,
        idempotency_key: Optional[str] = None,
    ) -> tuple[Transaction, Transaction]:
        validate_numeric_type(amount)
        if from_id == to_id:
            raise SameAccountTransferError(
                "Source and target accounts must be different"
            )
        amount = validate_positive_amount(amount)

        if idempotency_key is not None:
            if idempotency_key in self._idempotency_cache:
                cached = self._idempotency_cache[idempotency_key]
                if (
                    cached[0] == from_id
                    and cached[1] == to_id
                    and cached[2] == amount
                ):
                    return cached[3]
                else:
                    raise DuplicateTransferError(
                        f"Idempotency key {idempotency_key!r} reused "
                        f"with different parameters"
                    )

        from_acct = self._get_account(from_id)
        to_acct = self._get_account(to_id)

        if not from_acct.open:
            raise AccountClosedError(f"Source account {from_id} is closed")
        if not to_acct.open:
            raise AccountClosedError(f"Destination account {to_id} is closed")

        if from_acct.balance < amount:
            raise InsufficientFundsError(
                f"Insufficient funds in source account {from_id}"
            )

        self._check_daily_limit(from_acct, amount)

        from_balance_before = from_acct.balance
        from_balance_after = from_balance_before - amount

        to_balance_before = to_acct.balance
        to_balance_after = to_balance_before + amount

        out_txn = Transaction(
            txn_id=self._next_txn(),
            account_id=from_id,
            type="transfer_out",
            amount=-amount,
            balance_before=from_balance_before,
            balance_after=from_balance_after,
            timestamp=time.time(),
            description=f"Transfer of {amount} to account {to_id}",
            idempotency_key=idempotency_key,
        )

        in_txn = Transaction(
            txn_id=self._next_txn(),
            account_id=to_id,
            type="transfer_in",
            amount=amount,
            balance_before=to_balance_before,
            balance_after=to_balance_after,
            timestamp=time.time(),
            description=f"Transfer of {amount} from account {from_id}",
            idempotency_key=idempotency_key,
        )

        from_acct = self._update_account(from_acct, balance=from_balance_after)
        self._update_account(to_acct, balance=to_balance_after)
        self._update_withdrawn_today(from_acct, amount)

        self._add_transaction(from_id, out_txn)
        self._add_transaction(to_id, in_txn)

        result = (out_txn, in_txn)

        if idempotency_key is not None:
            self._idempotency_cache[idempotency_key] = (
                from_id,
                to_id,
                amount,
                result,
            )

        return result

    def history(self, account_id: int) -> list[Transaction]:
        self._get_account(account_id)
        return list(self.transactions.get(account_id, []))

    def set_daily_withdraw_limit(
        self, account_id: int, limit: Optional[Decimal]
    ) -> None:
        account = self._get_account(account_id)
        if limit is not None:
            validate_numeric_type(limit)
            limit = normalize_amount(limit)
            if limit < 0:
                raise InvalidAmountError(
                    f"Limit must be >= 0, got {limit}"
                )
        self._update_account(account, daily_withdraw_limit=limit)

    def accrue_interest(self, account_id: int, rate: Decimal) -> Transaction:
        validate_numeric_type(rate)
        rate = validate_nonnegative_amount(rate)
        account = self._get_account(account_id)
        if not account.open:
            raise AccountClosedError(f"Account {account_id} is closed")
        if account.kind != "savings":
            raise InvalidAccountKindError(
                f"Account {account_id} is {account.kind!r}, not 'savings'"
            )

        interest = (account.balance * rate).quantize(
            Decimal("0.01"), rounding=ROUND_DOWN
        )
        balance_before = account.balance
        balance_after = balance_before + interest
        self._update_account(account, balance=balance_after)

        txn = Transaction(
            txn_id=self._next_txn(),
            account_id=account_id,
            type="interest",
            amount=interest,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=time.time(),
            description=f"Interest accrued at rate {rate}",
        )
        self._add_transaction(account_id, txn)
        return txn

    def statement(self, account_id: int) -> dict:
        account = self._get_account(account_id)
        return {
            "opening": Decimal("0.00"),
            "closing": account.balance,
            "transactions": list(self.transactions.get(account_id, [])),
        }

    def total_assets(self) -> Decimal:
        total = Decimal("0.00")
        for acct in self.accounts.values():
            total += acct.balance
        return total

    def close_account(self, account_id: int) -> None:
        account = self._get_account(account_id)
        if account.balance != 0:
            raise InsufficientFundsError(
                f"Cannot close account {account_id} "
                f"with non-zero balance {account.balance}"
            )
        self._update_account(account, open=False)
        txn = Transaction(
            txn_id=self._next_txn(),
            account_id=account_id,
            type="close",
            amount=Decimal("0.00"),
            balance_before=account.balance,
            balance_after=account.balance,
            timestamp=time.time(),
            description="Account closed",
        )
        self._add_transaction(account_id, txn)
