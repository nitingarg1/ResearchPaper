from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, Iterator, List, Optional, Tuple

from .account import Account, AccountKind, AccountStatus
from .exceptions import (
    AccountClosedError,
    AccountNotFoundError,
    BankError,
    DailyWithdrawLimitExceededError,
    InsufficientFundsError,
    InvalidAccountKindError,
    InvalidAmountError,
)
from .transaction import Transaction, TransactionType


class Bank:
    def __init__(self) -> None:
        self._accounts: Dict[int, Account] = {}
        self._transactions: Dict[int, List[Transaction]] = defaultdict(list)
        self._next_account_id: Iterator[int] = iter(range(1, 10**9))
        self._next_txn_id: Iterator[int] = iter(range(1, 10**9))
        self._idempotency_keys: set = set()
        self._daily_withdrawals: Dict[int, Dict[date, Decimal]] = (
            defaultdict(lambda: defaultdict(Decimal))
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_account(self, account_id: int) -> Account:
        if account_id not in self._accounts:
            raise AccountNotFoundError(account_id)
        return self._accounts[account_id]

    def _assert_active(self, account: Account) -> None:
        if account.status != AccountStatus.ACTIVE:
            raise AccountClosedError(account.account_id)

    def _assert_positive(self, amount) -> Decimal:
        if isinstance(amount, Decimal):
            d = amount
        elif isinstance(amount, (int, float)):
            d = Decimal(str(amount))
        else:
            raise InvalidAmountError(amount)
        if d <= 0:
            raise InvalidAmountError(amount)
        return d

    def _record(
        self,
        account_id: int,
        txn_type: TransactionType,
        amount: Decimal,
        balance_before: Decimal,
        description: str = "",
        idempotency_key: Optional[str] = None,
        transfer_pair_id: Optional[int] = None,
    ) -> Transaction:
        txn_id = next(self._next_txn_id)
        txn = Transaction(
            txn_id=txn_id,
            account_id=account_id,
            type=txn_type,
            amount=amount,
            timestamp=datetime.utcnow(),
            balance_before=balance_before,
            balance_after=balance_before + amount,
            description=description,
            idempotency_key=idempotency_key,
            transfer_pair_id=transfer_pair_id,
        )
        self._transactions[account_id].append(txn)
        return txn

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = "checking") -> int:
        if not owner or not isinstance(owner, str):
            raise ValueError("Owner must be a non-empty string")
        try:
            kind_enum = AccountKind(kind)
        except ValueError:
            raise ValueError(
                f"Invalid account kind: {kind}. Must be 'checking' or 'savings'."
            )

        account_id = next(self._next_account_id)
        account = Account(
            account_id=account_id,
            owner=owner.strip(),
            kind=kind_enum,
        )
        self._accounts[account_id] = account
        return account_id

    def deposit(self, account_id: int, amount) -> Transaction:
        account = self._get_account(account_id)
        self._assert_active(account)
        amount = self._assert_positive(amount)

        before = account.balance
        account.balance += amount

        return self._record(
            account_id,
            TransactionType.DEPOSIT,
            amount,
            before,
            description=f"Deposit of {amount}",
        )

    def withdraw(self, account_id: int, amount) -> Transaction:
        account = self._get_account(account_id)
        self._assert_active(account)
        amount = self._assert_positive(amount)

        if account.balance < amount:
            raise InsufficientFundsError(account_id, account.balance, amount)

        today = date.today()
        daily_total = self._daily_withdrawals[account_id].get(today, Decimal("0"))
        if account.daily_withdraw_limit is not None:
            if daily_total + amount > account.daily_withdraw_limit:
                raise DailyWithdrawLimitExceededError(
                    account_id,
                    account.daily_withdraw_limit,
                    daily_total + amount,
                )

        self._daily_withdrawals[account_id][today] += amount

        before = account.balance
        account.balance -= amount

        return self._record(
            account_id,
            TransactionType.WITHDRAWAL,
            -amount,
            before,
            description=f"Withdrawal of {amount}",
        )

    def balance(self, account_id: int) -> Decimal:
        return self._get_account(account_id).balance

    def transfer(
        self,
        from_id: int,
        to_id: int,
        amount,
        idempotency_key: Optional[str] = None,
    ) -> Optional[Transaction]:
        if from_id == to_id:
            raise ValueError("Cannot transfer to the same account")

        if idempotency_key is not None and idempotency_key in self._idempotency_keys:
            return None

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)
        self._assert_active(from_account)
        self._assert_active(to_account)
        amount = self._assert_positive(amount)

        if from_account.balance < amount:
            raise InsufficientFundsError(
                from_id, from_account.balance, amount
            )

        today = date.today()
        daily_total = self._daily_withdrawals[from_id].get(today, Decimal("0"))
        if from_account.daily_withdraw_limit is not None:
            if daily_total + amount > from_account.daily_withdraw_limit:
                raise DailyWithdrawLimitExceededError(
                    from_id,
                    from_account.daily_withdraw_limit,
                    daily_total + amount,
                )

        if idempotency_key is not None:
            self._idempotency_keys.add(idempotency_key)

        self._daily_withdrawals[from_id][today] += amount

        from_before = from_account.balance
        to_before = to_account.balance

        from_account.balance -= amount
        to_account.balance += amount

        txn_from = self._record(
            from_id,
            TransactionType.TRANSFER_OUT,
            -amount,
            from_before,
            description=f"Transfer to account {to_id}",
            idempotency_key=idempotency_key,
        )

        txn_to = self._record(
            to_id,
            TransactionType.TRANSFER_IN,
            amount,
            to_before,
            description=f"Transfer from account {from_id}",
            idempotency_key=idempotency_key,
        )

        txn_from.transfer_pair_id = txn_to.txn_id
        txn_to.transfer_pair_id = txn_from.txn_id

        return txn_from

    def history(self, account_id: int) -> List[Transaction]:
        self._get_account(account_id)
        return list(self._transactions.get(account_id, []))

    def set_daily_withdraw_limit(self, account_id: int, limit) -> None:
        account = self._get_account(account_id)
        if limit is None:
            account.daily_withdraw_limit = None
        else:
            d = Decimal(str(limit))
            if d < 0:
                raise ValueError("Daily withdrawal limit must be non-negative")
            account.daily_withdraw_limit = d

    def accrue_interest(self, account_id: int, rate) -> None:
        account = self._get_account(account_id)
        self._assert_active(account)

        if account.kind != AccountKind.SAVINGS:
            raise InvalidAccountKindError(
                account_id, account.kind.value, "accrue_interest"
            )

        rate = Decimal(str(rate))
        if rate < 0:
            raise ValueError("Interest rate must be non-negative")

        interest = (account.balance * rate).quantize(Decimal("0.01"))
        if interest == 0:
            return

        before = account.balance
        account.balance += interest

        self._record(
            account_id,
            TransactionType.INTEREST,
            interest,
            before,
            description=f"Interest accrued at rate {rate}",
        )

    def statement(self, account_id: int) -> dict:
        self._get_account(account_id)
        txns = list(self._transactions.get(account_id, []))
        return {
            "opening": Decimal("0"),
            "closing": self._accounts[account_id].balance,
            "transactions": txns,
        }

    def total_assets(self) -> Decimal:
        return sum(
            a.balance
            for a in self._accounts.values()
            if a.status == AccountStatus.ACTIVE
        )

    def close_account(self, account_id: int) -> None:
        account = self._get_account(account_id)
        self._assert_active(account)

        if account.balance != 0:
            raise BankError(
                f"Cannot close account {account_id}: "
                f"balance is {account.balance}, must be 0"
            )

        account.status = AccountStatus.CLOSED
        account.closed_at = datetime.utcnow()
