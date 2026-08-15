import uuid
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_EVEN
from typing import Optional, Tuple

from bank.accounts import AccountRepository
from bank.exceptions import (
    AccountClosedError,
    AccountNotFoundError,
    CannotCloseWithBalanceError,
    DuplicateIdempotencyError,
    InvalidAccountKindError,
)
from bank.ledger import Ledger
from bank.models import (
    Account,
    AccountKind,
    IdempotencyRecord,
    Transaction,
    TransactionType,
)
from bank.validation import (
    normalize_amount,
    normalize_daily_withdraw_limit,
    normalize_non_negative_amount,
    validate_account_kind,
    validate_daily_withdraw_limit,
    validate_owner,
    validate_same_account,
    validate_sufficient_funds,
)


class OperationsFacade:
    def open_account(
        self, repo: AccountRepository, ledger: Ledger, owner: str, kind: str
    ) -> str:
        validate_owner(owner)
        validate_account_kind(kind)

        account_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        account_kind = AccountKind(kind)

        account = Account(
            account_id=account_id,
            owner=owner,
            kind=account_kind,
            balance=Decimal("0.00"),
            daily_withdraw_limit=None,
            is_closed=False,
            created_at=now,
            closed_at=None,
        )
        repo.add(account)

        opening_txn = Transaction(
            transaction_id=str(uuid.uuid4()),
            account_id=account_id,
            type=TransactionType.OPENING,
            amount=Decimal("0.00"),
            balance_before=Decimal("0.00"),
            balance_after=Decimal("0.00"),
            timestamp=now,
            related_account_id=None,
            idempotency_key=None,
            description=None,
        )
        ledger.record_transaction(opening_txn)

        return account_id

    def _require_account(
        self, repo: AccountRepository, account_id: str
    ) -> Account:
        account = repo.get(account_id)
        if account is None:
            raise AccountNotFoundError(f"account not found: {account_id}")
        return account

    def _require_account_open(self, account: Account) -> None:
        if account.is_closed:
            raise AccountClosedError(
                f"account {account.account_id} is closed"
            )

    def deposit(
        self,
        repo: AccountRepository,
        ledger: Ledger,
        account_id: str,
        raw_amount,
    ) -> Transaction:
        account = self._require_account(repo, account_id)
        self._require_account_open(account)
        amount = normalize_amount(raw_amount)

        balance_before = account.balance
        balance_after = balance_before + amount
        account.balance = balance_after
        repo.update(account)

        now = datetime.now(timezone.utc)
        txn = Transaction(
            transaction_id=str(uuid.uuid4()),
            account_id=account_id,
            type=TransactionType.DEPOSIT,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=now,
            related_account_id=None,
            idempotency_key=None,
            description=None,
        )
        ledger.record_transaction(txn)
        return txn

    def withdraw(
        self,
        repo: AccountRepository,
        ledger: Ledger,
        account_id: str,
        raw_amount,
    ) -> Transaction:
        account = self._require_account(repo, account_id)
        self._require_account_open(account)
        amount = normalize_amount(raw_amount)
        validate_sufficient_funds(account.balance, amount)

        today = datetime.now(timezone.utc).date()
        daily_total = ledger.get_daily_withdrawal_total(account_id, today)
        validate_daily_withdraw_limit(
            daily_total, amount, account.daily_withdraw_limit
        )

        balance_before = account.balance
        balance_after = balance_before - amount
        account.balance = balance_after
        repo.update(account)

        now = datetime.now(timezone.utc)
        txn = Transaction(
            transaction_id=str(uuid.uuid4()),
            account_id=account_id,
            type=TransactionType.WITHDRAWAL,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=now,
            related_account_id=None,
            idempotency_key=None,
            description=None,
        )
        ledger.record_transaction(txn)
        ledger.track_withdrawal(account_id, today, amount)
        return txn

    def balance(
        self, repo: AccountRepository, account_id: str
    ) -> Decimal:
        account = self._require_account(repo, account_id)
        return account.balance

    def transfer(
        self,
        repo: AccountRepository,
        ledger: Ledger,
        idempotency_store: dict[str, IdempotencyRecord],
        idempotency_txn_store: dict[str, Tuple[Transaction, Transaction]],
        from_id: str,
        to_id: str,
        raw_amount,
        idempotency_key: Optional[str] = None,
    ) -> Tuple[Transaction, Transaction]:
        validate_same_account(from_id, to_id)
        amount = normalize_amount(raw_amount)

        if idempotency_key is not None and idempotency_key in idempotency_store:
            record = idempotency_store[idempotency_key]
            if (
                record.from_id == from_id
                and record.to_id == to_id
                and record.amount == amount
            ):
                return idempotency_txn_store[idempotency_key]
            raise DuplicateIdempotencyError(
                f"idempotency key {idempotency_key!r} already used with "
                f"different parameters"
            )

        from_account = self._require_account(repo, from_id)
        self._require_account_open(from_account)
        to_account = self._require_account(repo, to_id)
        self._require_account_open(to_account)

        validate_sufficient_funds(from_account.balance, amount)

        today = datetime.now(timezone.utc).date()
        daily_total = ledger.get_daily_withdrawal_total(from_id, today)
        validate_daily_withdraw_limit(
            daily_total, amount, from_account.daily_withdraw_limit
        )

        now = datetime.now(timezone.utc)

        from_balance_before = from_account.balance
        from_balance_after = from_balance_before - amount
        from_account.balance = from_balance_after
        repo.update(from_account)

        to_balance_before = to_account.balance
        to_balance_after = to_balance_before + amount
        to_account.balance = to_balance_after
        repo.update(to_account)

        from_txn = Transaction(
            transaction_id=str(uuid.uuid4()),
            account_id=from_id,
            type=TransactionType.TRANSFER_OUT,
            amount=amount,
            balance_before=from_balance_before,
            balance_after=from_balance_after,
            timestamp=now,
            related_account_id=to_id,
            idempotency_key=idempotency_key,
            description=None,
        )
        to_txn = Transaction(
            transaction_id=str(uuid.uuid4()),
            account_id=to_id,
            type=TransactionType.TRANSFER_IN,
            amount=amount,
            balance_before=to_balance_before,
            balance_after=to_balance_after,
            timestamp=now,
            related_account_id=from_id,
            idempotency_key=idempotency_key,
            description=None,
        )

        ledger.record_transaction(from_txn)
        ledger.record_transaction(to_txn)
        ledger.track_withdrawal(from_id, today, amount)

        if idempotency_key is not None:
            idempotency_store[idempotency_key] = IdempotencyRecord(
                idempotency_key=idempotency_key,
                from_id=from_id,
                to_id=to_id,
                amount=amount,
                timestamp=now,
            )
            idempotency_txn_store[idempotency_key] = (from_txn, to_txn)

        return (from_txn, to_txn)

    def history(
        self, repo: AccountRepository, ledger: Ledger, account_id: str
    ) -> list[Transaction]:
        self._require_account(repo, account_id)
        return ledger.get_transactions(account_id)

    def set_daily_withdraw_limit(
        self,
        repo: AccountRepository,
        account_id: str,
        raw_limit,
    ) -> None:
        account = self._require_account(repo, account_id)
        self._require_account_open(account)
        limit = normalize_daily_withdraw_limit(raw_limit)
        account.daily_withdraw_limit = limit
        repo.update(account)

    def accrue_interest(
        self,
        repo: AccountRepository,
        ledger: Ledger,
        account_id: str,
        raw_rate,
    ) -> Transaction:
        account = self._require_account(repo, account_id)
        self._require_account_open(account)

        if account.kind != AccountKind.SAVINGS:
            raise InvalidAccountKindError(
                f"interest can only be accrued on savings accounts, "
                f"got {account.kind.value}"
            )

        rate = normalize_non_negative_amount(raw_rate)

        interest = (account.balance * rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN
        )

        balance_before = account.balance
        balance_after = balance_before + interest
        account.balance = balance_after
        repo.update(account)

        now = datetime.now(timezone.utc)
        txn = Transaction(
            transaction_id=str(uuid.uuid4()),
            account_id=account_id,
            type=TransactionType.INTEREST,
            amount=interest,
            balance_before=balance_before,
            balance_after=balance_after,
            timestamp=now,
            related_account_id=None,
            idempotency_key=None,
            description=None,
        )
        ledger.record_transaction(txn)
        return txn

    def statement(
        self, repo: AccountRepository, ledger: Ledger, account_id: str
    ) -> dict:
        account = self._require_account(repo, account_id)
        return {
            "opening": Decimal("0.00"),
            "closing": account.balance,
            "transactions": ledger.get_transactions(account_id),
        }

    def total_assets(
        self, repo: AccountRepository
    ) -> Decimal:
        total = sum(
            (a.balance for a in repo.get_all_active()), Decimal("0.00")
        )
        return total

    def close_account(
        self,
        repo: AccountRepository,
        ledger: Ledger,
        account_id: str,
    ) -> None:
        account = self._require_account(repo, account_id)
        self._require_account_open(account)

        if account.balance != Decimal("0"):
            raise CannotCloseWithBalanceError(
                f"cannot close account {account_id} with non-zero balance: "
                f"{account.balance}"
            )

        now = datetime.now(timezone.utc)
        account.is_closed = True
        account.closed_at = now
        repo.update(account)

        closing_txn = Transaction(
            transaction_id=str(uuid.uuid4()),
            account_id=account_id,
            type=TransactionType.CLOSING,
            amount=Decimal("0.00"),
            balance_before=Decimal("0.00"),
            balance_after=Decimal("0.00"),
            timestamp=now,
            related_account_id=None,
            idempotency_key=None,
            description=None,
        )
        ledger.record_transaction(closing_txn)
