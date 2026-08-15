from decimal import Decimal, ROUND_HALF_EVEN
from .models import Account
from .validation import (
    validate_owner,
    validate_kind,
    validate_amount,
    validate_account_id,
    validate_account_exists,
)
from .errors import InsufficientFundsError


class Engine:
    def __init__(self):
        self._accounts: dict[int, Account] = {}
        self._next_account_id: int = 1
        self._daily_withdraw_tracker: dict[int, dict[str, Decimal]] = {}
        self._audit = None
        self._limits = None

    def set_audit(self, audit):
        self._audit = audit

    def set_limits(self, limits):
        self._limits = limits

    def _store(self, value) -> Decimal:
        return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    def open_account(self, owner: str, kind: str = "checking") -> int:
        owner = validate_owner(owner)
        validate_kind(kind)
        account_id = self._next_account_id
        self._next_account_id += 1
        account = Account(
            account_id=account_id,
            owner=owner,
            kind=kind,
            balance=Decimal("0.00"),
        )
        self._accounts[account_id] = account
        if self._audit:
            self._audit.append(
                account_id=account_id,
                kind="deposit",
                amount=Decimal("0.00"),
                balance_after=Decimal("0.00"),
                description="Account opened",
            )
        return account_id

    def deposit(self, account_id: int, amount: Decimal) -> Decimal:
        account = validate_account_id(self._accounts, account_id, require_open=True)
        amount = validate_amount(amount)
        amount = self._store(amount)
        account.balance = self._store(account.balance + amount)
        if self._audit:
            self._audit.append(
                account_id=account_id,
                kind="deposit",
               amount=amount,
                balance_after=account.balance,
                description=f"Deposit of {amount}",
            )
        return account.balance

    def withdraw(self, account_id: int, amount: Decimal) -> Decimal:
        account = validate_account_id(self._accounts, account_id, require_open=True)
        amount = validate_amount(amount)
        amount = self._store(amount)
        if amount > account.balance:
            raise InsufficientFundsError(
                f"Insufficient funds: balance {account.balance} < withdrawal {amount}"
            )
        if self._limits:
            self._limits.check_daily_limit(account_id, amount)
        account.balance = self._store(account.balance - amount)
        if self._audit:
            self._audit.append(
                account_id=account_id,
                kind="withdrawal",
                amount=-amount,
                balance_after=account.balance,
                description=f"Withdrawal of {amount}",
            )
        if self._limits:
            self._limits.record_withdrawal(account_id, amount)
        return account.balance

    def balance(self, account_id: int) -> Decimal:
        account = validate_account_id(self._accounts, account_id, require_open=False)
        return account.balance

    def total_assets(self) -> Decimal:
        total = sum(
            acc.balance for acc in self._accounts.values() if acc.is_open
        )
        return self._store(total)
