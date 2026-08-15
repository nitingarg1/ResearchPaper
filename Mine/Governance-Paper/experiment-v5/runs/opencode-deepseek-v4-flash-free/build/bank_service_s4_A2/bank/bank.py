from .account import Account, validate_positive_amount
from .errors import (
    AccountNotFoundError,
    InvalidAmountError,
    OperationNotAllowedError,
    IdempotencyKeyAlreadyUsedError,
)


class Bank:
    def __init__(self):
        self._accounts = {}
        self._idempotency_keys = set()

    def _get_account(self, account_id):
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account {account_id} not found")
        return account

    def open_account(self, owner, kind='checking'):
        if kind not in ('checking', 'savings'):
            raise ValueError(
                f"Account kind must be 'checking' or 'savings', got {kind!r}"
            )
        account = Account(owner, kind)
        self._accounts[account.account_id] = account
        return account.account_id

    def deposit(self, account_id, amount):
        account = self._get_account(account_id)
        return account.deposit(amount)

    def withdraw(self, account_id, amount):
        account = self._get_account(account_id)
        return account.withdraw(amount)

    def balance(self, account_id):
        account = self._get_account(account_id)
        return account.get_balance()

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        if idempotency_key is not None:
            if idempotency_key in self._idempotency_keys:
                raise IdempotencyKeyAlreadyUsedError(
                    f"Idempotency key {idempotency_key!r} has already been used"
                )

        validate_positive_amount(amount)

        if from_id == to_id:
            raise OperationNotAllowedError("Cannot transfer to the same account")

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)

        from_account.withdraw(
            amount,
            txn_type='transfer_out',
            description=f"Transfer to {to_id}",
        )
        try:
            to_account.deposit(
                amount,
                txn_type='transfer_in',
                description=f"Transfer from {from_id}",
            )
        except Exception:
            from_account.deposit(
                amount,
                txn_type='transfer_reversal',
                description=f"Rollback of failed transfer to {to_id}",
            )
            raise

        if idempotency_key is not None:
            self._idempotency_keys.add(idempotency_key)

        return True

    def history(self, account_id):
        account = self._get_account(account_id)
        return account.get_history()

    def set_daily_withdraw_limit(self, account_id, limit):
        account = self._get_account(account_id)
        if limit is not None:
            if not isinstance(limit, (int, float)):
                raise InvalidAmountError(
                    f"Limit must be a number or None, got {type(limit).__name__}"
                )
            if limit < 0:
                raise InvalidAmountError(
                    f"Withdraw limit must be non-negative, got {limit}"
                )
        account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id, rate):
        account = self._get_account(account_id)
        return account.accrue_interest(rate)

    def statement(self, account_id):
        account = self._get_account(account_id)
        return account.get_statement()

    def total_assets(self):
        return sum(a.balance for a in self._accounts.values())

    def close_account(self, account_id):
        account = self._get_account(account_id)
        return account.close()
