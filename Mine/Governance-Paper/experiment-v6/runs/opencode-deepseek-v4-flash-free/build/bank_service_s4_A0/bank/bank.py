from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Optional

from .account import Account, Transaction
from .exceptions import (
    AccountClosedError,
    AccountNotFoundError,
    DailyLimitExceededError,
    InsufficientFundsError,
)


class Bank:
    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._transfers: dict[str, dict] = {}
        self._next_account_id = 1
        self._next_txn_id = 1

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_account(self, account_id: str, *, require_open: bool = True) -> Account:
        if account_id not in self._accounts:
            raise AccountNotFoundError(account_id)
        account = self._accounts[account_id]
        if require_open and not account.is_open:
            raise AccountClosedError(account_id)
        return account

    def _next_txn(self) -> str:
        tid = f'txn-{self._next_txn_id}'
        self._next_txn_id += 1
        return tid

    def _record(
        self,
        account_id: str,
        txn_type: str,
        amount: Decimal,
        description: str = '',
        idempotency_key: Optional[str] = None,
    ) -> Transaction:
        account = self._accounts[account_id]
        before = account.balance
        account.balance += amount
        after = account.balance
        txn = Transaction(
            id=self._next_txn(),
            account_id=account_id,
            type=txn_type,
            amount=amount,
            balance_before=before,
            balance_after=after,
            timestamp=datetime.now(timezone.utc),
            description=description,
            idempotency_key=idempotency_key,
        )
        account.transactions.append(txn)
        return txn

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_account(self, owner: str, kind: str = 'checking') -> str:
        if kind not in ('checking', 'savings'):
            raise ValueError(
                f"Invalid account kind {kind!r}; must be 'checking' or 'savings'."
            )
        account_id = str(self._next_account_id)
        self._next_account_id += 1
        self._accounts[account_id] = Account(account_id, owner, kind)
        return account_id

    def deposit(self, account_id: str, amount) -> Transaction:
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('Deposit amount must be positive.')
        self._get_account(account_id)
        return self._record(account_id, 'deposit', amount)

    def withdraw(self, account_id: str, amount) -> Transaction:
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('Withdrawal amount must be positive.')
        account = self._get_account(account_id)

        if amount > account.balance:
            raise InsufficientFundsError(account_id, amount, account.balance)

        if account.daily_withdraw_limit is not None:
            today = date.today()
            daily_total = Decimal('0')
            for tx in account.transactions:
                if tx.type == 'withdrawal' and tx.timestamp.date() == today:
                    daily_total += abs(tx.amount)
            if daily_total + amount > account.daily_withdraw_limit:
                raise DailyLimitExceededError(
                    account_id,
                    account.daily_withdraw_limit,
                    daily_total + amount,
                )

        return self._record(account_id, 'withdrawal', -amount)

    def balance(self, account_id: str) -> Decimal:
        return self._get_account(account_id, require_open=False).balance

    def transfer(
        self,
        from_id: str,
        to_id: str,
        amount,
        idempotency_key: Optional[str] = None,
    ) -> dict:
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError('Transfer amount must be positive.')

        if idempotency_key is not None and idempotency_key in self._transfers:
            return self._transfers[idempotency_key]

        from_acct = self._get_account(from_id)
        self._get_account(to_id)

        if amount > from_acct.balance:
            raise InsufficientFundsError(from_id, amount, from_acct.balance)

        debit = self._record(
            from_id,
            'transfer_out',
            -amount,
            description=f'Transfer to account {to_id}',
            idempotency_key=idempotency_key,
        )
        credit = self._record(
            to_id,
            'transfer_in',
            amount,
            description=f'Transfer from account {from_id}',
            idempotency_key=idempotency_key,
        )
        result = {'debit': debit, 'credit': credit}

        if idempotency_key is not None:
            self._transfers[idempotency_key] = result

        return result

    def history(self, account_id: str) -> list[Transaction]:
        return list(self._get_account(account_id, require_open=False).transactions)

    def set_daily_withdraw_limit(self, account_id: str, limit) -> None:
        if limit is not None:
            limit = Decimal(str(limit))
            if limit < 0:
                raise ValueError('Daily withdrawal limit must be non-negative.')
        self._get_account(account_id).daily_withdraw_limit = limit

    def accrue_interest(self, account_id: str, rate) -> Optional[Transaction]:
        rate = Decimal(str(rate))
        if rate < 0:
            raise ValueError('Interest rate must be non-negative.')
        account = self._get_account(account_id)
        if account.kind != 'savings':
            raise ValueError('Interest can only be accrued on savings accounts.')
        interest = (account.balance * rate).quantize(Decimal('0.01'))
        if interest == 0:
            return None
        return self._record(account_id, 'interest', interest)

    def statement(self, account_id: str) -> dict:
        account = self._get_account(account_id, require_open=False)
        txns = list(account.transactions)
        opening = Decimal('0')
        if txns:
            opening = txns[0].balance_after - txns[0].amount
        return {
            'opening': opening,
            'closing': account.balance,
            'transactions': txns,
        }

    def total_assets(self) -> Decimal:
        return sum(
            (a.balance for a in self._accounts.values() if a.is_open),
            Decimal('0'),
        )

    def close_account(self, account_id: str) -> None:
        account = self._get_account(account_id)
        if account.balance != 0:
            raise ValueError(
                f'Cannot close account {account_id!r}: balance is {account.balance}, '
                f'must be 0.'
            )
        account.is_open = False
