from datetime import date

from bank.exceptions import (
    AccountNotFoundError,
    InvalidAmountError,
    InsufficientFundsError,
    AccountClosedError,
    DailyWithdrawLimitExceededError,
    SavingsOnlyError,
    SameAccountTransferError,
    IdempotencyConflictError,
)
from bank.account import Account
from bank.transaction import Transaction


class Bank:

    def __init__(self):
        self._accounts = {}
        self._idempotency_store = {}

    def _get_account(self, account_id):
        acct = self._accounts.get(account_id)
        if acct is None:
            raise AccountNotFoundError(f"Account {account_id!r} not found")
        return acct

    def _require_open(self, account):
        if account.is_closed:
            raise AccountClosedError(
                f"Account {account.account_id!r} is closed"
            )

    def _require_positive(self, amount, label='amount'):
        if not isinstance(amount, (int, float)):
            raise InvalidAmountError(f"{label} must be a number")
        if amount <= 0:
            raise InvalidAmountError(f"{label} must be positive")

    def _check_daily_limit(self, account, amount):
        if account.daily_withdraw_limit is None:
            return
        today = date.today()
        if account.last_withdraw_date != today:
            account.daily_withdrawn_today = 0.0
            account.last_withdraw_date = today
        if account.daily_withdrawn_today + amount > account.daily_withdraw_limit:
            raise DailyWithdrawLimitExceededError(
                f"Daily withdraw limit {account.daily_withdraw_limit} "
                f"would be exceeded"
            )

    def _record(self, account, txn_type, amount, balance_after,
                counterparty=None, description=None, idempotency_key=None):
        txn = Transaction(
            txn_type=txn_type,
            amount=amount,
            balance_after=balance_after,
            account_id=account.account_id,
            counterparty=counterparty,
            description=description,
            idempotency_key=idempotency_key,
        )
        account.transactions.append(txn)
        return txn

    # ---- public API --------------------------------------------------------

    def open_account(self, owner, kind='checking'):
        acct = Account(owner, kind)
        self._accounts[acct.account_id] = acct
        return acct.account_id

    def deposit(self, account_id, amount):
        self._require_positive(amount)
        acct = self._get_account(account_id)
        self._require_open(acct)
        acct.balance += amount
        txn = self._record(acct, 'deposit', amount, acct.balance)
        return txn.to_dict()

    def withdraw(self, account_id, amount):
        self._require_positive(amount)
        acct = self._get_account(account_id)
        self._require_open(acct)
        self._check_daily_limit(acct, amount)
        if acct.balance < amount:
            raise InsufficientFundsError(
                f"Account {account_id!r} has insufficient funds; "
                f"balance {acct.balance}, requested {amount}"
            )
        acct.balance -= amount
        acct.daily_withdrawn_today += amount
        acct.last_withdraw_date = date.today()
        txn = self._record(acct, 'withdrawal', amount, acct.balance)
        return txn.to_dict()

    def balance(self, account_id):
        return self._get_account(account_id).balance

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        if idempotency_key is not None:
            cached = self._idempotency_store.get(idempotency_key)
            if cached is not None:
                return cached

        self._require_positive(amount)
        if from_id == to_id:
            raise SameAccountTransferError(
                "Source and destination accounts must differ"
            )

        from_acct = self._get_account(from_id)
        to_acct = self._get_account(to_id)
        self._require_open(from_acct)
        self._require_open(to_acct)

        self._check_daily_limit(from_acct, amount)
        if from_acct.balance < amount:
            raise InsufficientFundsError(
                f"Account {from_id!r} has insufficient funds for transfer; "
                f"balance {from_acct.balance}, requested {amount}"
            )

        from_acct.balance -= amount
        from_acct.daily_withdrawn_today += amount
        from_acct.last_withdraw_date = date.today()
        to_acct.balance += amount

        out = self._record(
            from_acct, 'transfer_out', amount, from_acct.balance,
            counterparty=to_id,
            description=f"Transfer to account {to_id}",
            idempotency_key=idempotency_key,
        )
        inc = self._record(
            to_acct, 'transfer_in', amount, to_acct.balance,
            counterparty=from_id,
            description=f"Transfer from account {from_id}",
            idempotency_key=idempotency_key,
        )

        result = {'from_transaction': out.to_dict(), 'to_transaction': inc.to_dict()}
        if idempotency_key is not None:
            self._idempotency_store[idempotency_key] = result
        return result

    def history(self, account_id):
        acct = self._get_account(account_id)
        return [txn.to_dict() for txn in acct.transactions]

    def set_daily_withdraw_limit(self, account_id, limit):
        if limit is not None and (not isinstance(limit, (int, float)) or limit < 0):
            raise InvalidAmountError("Limit must be a non-negative number or None")
        acct = self._get_account(account_id)
        acct.daily_withdraw_limit = limit
        acct.daily_withdrawn_today = 0.0
        acct.last_withdraw_date = date.today()

    def accrue_interest(self, account_id, rate):
        acct = self._get_account(account_id)
        self._require_open(acct)
        if acct.kind != 'savings':
            raise SavingsOnlyError(
                f"Account {account_id!r} is not a savings account; "
                f"interest can only be accrued on savings accounts"
            )
        if not isinstance(rate, (int, float)) or rate < 0:
            raise InvalidAmountError("Rate must be a non-negative number")
        interest = acct.balance * rate
        acct.balance += interest
        txn = self._record(
            acct, 'interest', interest, acct.balance,
            description=f"Interest accrued at rate {rate}",
        )
        return txn.to_dict()

    def statement(self, account_id):
        acct = self._get_account(account_id)
        txns = [txn.to_dict() for txn in acct.transactions]
        return {
            'opening': 0.0,
            'closing': acct.balance,
            'transactions': txns,
        }

    def total_assets(self):
        return sum(acct.balance for acct in self._accounts.values())

    def close_account(self, account_id):
        acct = self._get_account(account_id)
        if acct.is_closed:
            raise AccountClosedError(
                f"Account {account_id!r} is already closed"
            )
        if acct.balance != 0:
            raise InvalidAmountError(
                f"Cannot close account {account_id!r}: "
                f"balance is {acct.balance}, must be 0"
            )
        acct.is_closed = True
        txn = self._record(acct, 'account_closed', 0, 0.0)
        return txn.to_dict()
