from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import ROUND_HALF_EVEN, Decimal
from uuid import uuid4

from bank._account import Account, Transaction
from bank._audit import AuditEntry, AuditLog
from bank._errors import (
    AccountBalanceNotZeroError,
    AccountClosedError,
    AccountNotFoundError,
    DailyLimitExceededError,
    InsufficientFundsError,
    LimitExceededError,
    ValidationError,
)
from bank._interest import InterestAccrualEngine
from bank._limits import DailyWithdrawLimitManager
from bank._statement import StatementBuilder
def _to_decimal(value, name: str = 'amount') -> Decimal:
    if isinstance(value, Decimal):
        d = value
    elif isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        d = Decimal(str(value))
    else:
        try:
            d = Decimal(str(value))
        except Exception:
            raise ValidationError(f'{name} must be a valid number')
    if d.is_nan() or d.is_infinite():
        raise ValidationError(f'{name} must not be NaN or infinity')
    return d


class Bank:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._audit_log = AuditLog()
        self._limit_manager = DailyWithdrawLimitManager()
        self._interest_engine = InterestAccrualEngine()
        self._statement_builder = StatementBuilder()
        self._idempotency_store: dict[str, tuple[str, str, Decimal, Transaction, Transaction]] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_exists(self, account_id: str) -> Account:
        acc = self._accounts.get(account_id)
        if acc is None:
            raise AccountNotFoundError(f'Account {account_id!r} not found')
        return acc

    def _ensure_open(self, account: Account) -> None:
        if account.is_closed:
            raise AccountClosedError(
                f'Account {account.account_id!r} is closed',
            )

    def _validate_amount(self, amount: Decimal, name: str = 'amount') -> Decimal:
        if amount <= Decimal('0'):
            raise ValidationError(f'{name} must be positive')
        exponent = amount.as_tuple().exponent
        if exponent < -2:
            raise ValidationError(
                f'{name} must have at most 2 decimal places',
            )
        if amount > Decimal('1000000000.00'):
            raise LimitExceededError(
                f'{name} must not exceed 1,000,000,000.00',
            )
        return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)

    def _audit(self, event_type: str, account_id: str | None = None,
               details: dict | None = None) -> None:
        self._audit_log.append(AuditEntry(
            entry_id=str(uuid4()),
            event_type=event_type,
            account_id=account_id,
            details=details or {},
            timestamp=datetime.now(timezone.utc),
        ))

    # ------------------------------------------------------------------
    # 4.1 open_account
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        owner_stripped = owner.strip() if isinstance(owner, str) else owner
        if not isinstance(owner, str) or not owner_stripped:
            raise ValidationError('owner must be a non-empty string')
        if len(owner) > 200:
            raise ValidationError('owner must not exceed 200 characters')
        if kind not in ('checking', 'savings'):
            raise ValidationError(
                "kind must be 'checking' or 'savings'",
            )

        account_id = str(uuid4())
        acc = Account(
            account_id=account_id,
            owner=owner_stripped,
            kind=kind,
        )
        self._accounts[account_id] = acc
        self._audit('account_opened', account_id, {
            'owner': owner_stripped,
            'kind': kind,
        })
        return account_id

    # ------------------------------------------------------------------
    # 4.2 deposit
    # ------------------------------------------------------------------

    def deposit(self, account_id: str, amount: Decimal | int | float) -> Transaction:
        acc = self._ensure_exists(account_id)
        self._ensure_open(acc)
        d = _to_decimal(amount)
        d = self._validate_amount(d)

        balance_before = acc.balance
        balance_after = (balance_before + d).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_EVEN,
        )

        txn = Transaction(
            transaction_id=str(uuid4()),
            account_id=account_id,
            type='deposit',
            amount=d,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=datetime.now(timezone.utc),
        )
        acc.transactions.append(txn)
        acc.balance = balance_after
        self._audit('deposit', account_id, {
            'amount': str(d),
            'transaction_id': txn.transaction_id,
        })
        return txn

    # ------------------------------------------------------------------
    # 4.3 withdraw
    # ------------------------------------------------------------------

    def withdraw(self, account_id: str, amount: Decimal | int | float) -> Transaction:
        acc = self._ensure_exists(account_id)
        self._ensure_open(acc)
        d = _to_decimal(amount)
        d = self._validate_amount(d)

        if d > acc.balance:
            raise InsufficientFundsError('Insufficient funds')

        if acc.kind == 'savings':
            min_balance = Decimal('0.00')
            if acc.balance - d < min_balance:
                raise InsufficientFundsError(
                    'Savings account must maintain minimum balance of 0.00',
                )

        self._limit_manager.check_and_update(acc, d)

        balance_before = acc.balance
        balance_after = (balance_before - d).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_EVEN,
        )

        txn = Transaction(
            transaction_id=str(uuid4()),
            account_id=account_id,
            type='withdrawal',
            amount=d,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=datetime.now(timezone.utc),
        )
        acc.transactions.append(txn)
        acc.balance = balance_after
        self._audit('withdrawal', account_id, {
            'amount': str(d),
            'transaction_id': txn.transaction_id,
        })
        return txn

    # ------------------------------------------------------------------
    # 4.4 balance
    # ------------------------------------------------------------------

    def balance(self, account_id: str) -> Decimal:
        acc = self._ensure_exists(account_id)
        return acc.balance

    # ------------------------------------------------------------------
    # 4.5 transfer
    # ------------------------------------------------------------------

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount: Decimal | int | float,
        idempotency_key: str | None = None,
    ) -> tuple[Transaction, Transaction]:
        if idempotency_key is not None and idempotency_key in self._idempotency_store:
            stored_from, stored_to, stored_amount, out_txn, in_txn = self._idempotency_store[idempotency_key]
            if (stored_from, stored_to, stored_amount) != (from_id, to_id, _to_decimal(amount)):
                raise ValidationError(
                    'idempotency_key reused with different parameters',
                )
            return (out_txn, in_txn)

        from_acc = self._ensure_exists(from_id)
        to_acc = self._ensure_exists(to_id)
        self._ensure_open(from_acc)
        self._ensure_open(to_acc)

        if from_id == to_id:
            raise ValidationError('cannot transfer to the same account')

        d = _to_decimal(amount)
        d = self._validate_amount(d)

        if d > from_acc.balance:
            raise InsufficientFundsError('Insufficient funds for transfer')

        self._limit_manager.check_and_update(from_acc, d)

        from_balance_before = from_acc.balance
        from_balance_after = (from_balance_before - d).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_EVEN,
        )
        to_balance_before = to_acc.balance
        to_balance_after = (to_balance_before + d).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_EVEN,
        )

        now = datetime.now(timezone.utc)
        out_txn = Transaction(
            transaction_id=str(uuid4()),
            account_id=from_id,
            type='transfer_out',
            amount=d,
            balance_before=from_balance_before,
            balance_after=from_balance_after,
            timestamp=now,
            counterparty_id=to_id,
            idempotency_key=idempotency_key,
        )
        in_txn = Transaction(
            transaction_id=str(uuid4()),
            account_id=to_id,
            type='transfer_in',
            amount=d,
            balance_before=to_balance_before,
            balance_after=to_balance_after,
            timestamp=now,
            counterparty_id=from_id,
            idempotency_key=idempotency_key,
        )

        from_acc.transactions.append(out_txn)
        from_acc.balance = from_balance_after
        to_acc.transactions.append(in_txn)
        to_acc.balance = to_balance_after

        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = (from_id, to_id, d, out_txn, in_txn)

        self._audit('transfer', from_id, {
            'amount': str(d),
            'from_id': from_id,
            'to_id': to_id,
            'outgoing_txn_id': out_txn.transaction_id,
            'incoming_txn_id': in_txn.transaction_id,
            'idempotency_key': idempotency_key,
        })
        return (out_txn, in_txn)

    # ------------------------------------------------------------------
    # 4.6 history
    # ------------------------------------------------------------------

    def history(self, account_id: str) -> list[Transaction]:
        acc = self._ensure_exists(account_id)
        return list(acc.transactions)

    # ------------------------------------------------------------------
    # 4.7 set_daily_withdraw_limit
    # ------------------------------------------------------------------

    def set_daily_withdraw_limit(
        self,
        account_id: str,
        limit: Decimal | int | float | None,
    ) -> None:
        acc = self._ensure_exists(account_id)
        self._ensure_open(acc)

        if limit is None:
            acc.daily_withdraw_limit = None
            acc.daily_withdrawn_today = Decimal('0.00')
        else:
            d = _to_decimal(limit)
            if d < Decimal('0'):
                raise ValidationError('limit must be non-negative')
            exponent = d.as_tuple().exponent
            if exponent < -2:
                raise ValidationError(
                    'limit must have at most 2 decimal places',
                )
            acc.daily_withdraw_limit = d.quantize(
                Decimal('0.01'), rounding=ROUND_HALF_EVEN,
            )

        self._audit('limit_changed', account_id, {
            'limit': str(limit),
        })

    # ------------------------------------------------------------------
    # 4.8 accrue_interest
    # ------------------------------------------------------------------

    def accrue_interest(
        self,
        account_id: str,
        rate: Decimal | int | float,
    ) -> Transaction:
        acc = self._ensure_exists(account_id)
        self._ensure_open(acc)

        if acc.kind != 'savings':
            raise ValidationError(
                'interest can only be accrued on savings accounts',
            )

        d = _to_decimal(rate, name='rate')
        if d < Decimal('0'):
            raise ValidationError('rate must be non-negative')
        if d >= Decimal('1'):
            raise ValidationError(
                'rate must be strictly less than 1.0 (100%)',
            )
        exp = d.as_tuple().exponent
        if exp < -6:
            raise ValidationError(
                'rate must have at most 6 decimal places',
            )

        txn = self._interest_engine.compute_interest(acc, d, str(uuid4()))
        acc.transactions.append(txn)
        acc.balance = txn.balance_after

        self._audit('interest_accrued', account_id, {
            'rate': str(d),
            'interest': str(txn.amount),
            'transaction_id': txn.transaction_id,
        })
        return txn

    # ------------------------------------------------------------------
    # 4.9 statement
    # ------------------------------------------------------------------

    def statement(
        self,
        account_id: str,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> dict:
        acc = self._ensure_exists(account_id)
        return self._statement_builder.build(acc, from_date, to_date)

    # ------------------------------------------------------------------
    # 4.10 total_assets
    # ------------------------------------------------------------------

    def total_assets(self) -> Decimal:
        return sum(
            (acc.balance for acc in self._accounts.values() if not acc.is_closed),
            Decimal('0.00'),
        )

    # ------------------------------------------------------------------
    # 4.11 close_account
    # ------------------------------------------------------------------

    def close_account(self, account_id: str) -> None:
        acc = self._ensure_exists(account_id)
        if acc.is_closed:
            raise AccountClosedError(
                f'Account {account_id!r} is already closed',
            )
        if acc.balance != Decimal('0.00'):
            raise AccountBalanceNotZeroError(
                'Cannot close account with non-zero balance',
            )
        acc.is_closed = True
        acc.closed_at = datetime.now(timezone.utc)
        self._audit('account_closed', account_id)
