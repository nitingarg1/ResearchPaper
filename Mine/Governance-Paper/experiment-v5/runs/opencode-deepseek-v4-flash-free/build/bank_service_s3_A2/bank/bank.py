from decimal import Decimal

from .account import Account
from .exceptions import (
    AccountNotFoundError,
    InvalidAmountError,
    OperationNotAllowedError,
)


class Bank:
    def __init__(self):
        self._accounts = {}
        self._idempotency_keys = {}

    def _get_account(self, account_id):
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account {account_id} not found")
        return account

    def open_account(self, owner, kind="checking"):
        if kind not in ("checking", "savings"):
            raise InvalidAmountError(
                "Account kind must be 'checking' or 'savings'"
            )
        account = Account(owner, kind)
        self._accounts[account.account_id] = account
        return account.account_id

    def deposit(self, account_id, amount):
        amount = Decimal(str(amount))
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive")
        account = self._get_account(account_id)
        return account.deposit(amount)

    def withdraw(self, account_id, amount):
        amount = Decimal(str(amount))
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive")
        account = self._get_account(account_id)
        return account.withdraw(amount)

    def balance(self, account_id):
        account = self._get_account(account_id)
        return account.get_balance()

    def transfer(self, from_id, to_id, amount, idempotency_key=None):
        if idempotency_key is not None:
            cached = self._idempotency_keys.get(idempotency_key)
            if cached is not None:
                return cached

        amount = Decimal(str(amount))
        if amount <= 0:
            raise InvalidAmountError("Transfer amount must be positive")

        from_account = self._get_account(from_id)
        to_account = self._get_account(to_id)

        if from_id == to_id:
            raise OperationNotAllowedError(
                "Cannot transfer to the same account"
            )
        if not from_account.is_open:
            raise AccountNotFoundError(
                f"Source account {from_id} is closed"
            )
        if not to_account.is_open:
            raise AccountNotFoundError(
                f"Destination account {to_id} is closed"
            )

        if amount > from_account.balance:
            from .exceptions import InsufficientFundsError
            raise InsufficientFundsError(from_account.balance, amount)

        from_account._check_and_apply_daily_limit(amount)

        from_account.balance -= amount
        from_account._record_transaction(
            "transfer_out", amount, f"Transfer to {to_id}"
        )
        to_account.balance += amount
        to_account._record_transaction(
            "transfer_in", amount, f"Transfer from {from_id}"
        )

        result = {
            "from_balance": from_account.balance,
            "to_balance": to_account.balance,
        }

        if idempotency_key is not None:
            self._idempotency_keys[idempotency_key] = result

        return result

    def history(self, account_id):
        account = self._get_account(account_id)
        return account.get_history()

    def set_daily_withdraw_limit(self, account_id, limit):
        account = self._get_account(account_id)
        if limit is not None:
            limit = Decimal(str(limit))
            if limit < 0:
                raise InvalidAmountError(
                    "Daily withdrawal limit cannot be negative"
                )
        account.daily_withdraw_limit = limit

    def accrue_interest(self, account_id, rate):
        account = self._get_account(account_id)
        if account.kind != "savings":
            raise OperationNotAllowedError(
                "Interest can only be accrued on savings accounts"
            )
        rate = Decimal(str(rate))
        if rate <= 0:
            raise InvalidAmountError("Interest rate must be positive")
        interest = (account.balance * rate).quantize(Decimal("0.01"))
        account.balance += interest
        account._record_transaction(
            "interest", interest, f"Interest accrued at rate {rate}"
        )
        return interest

    def statement(self, account_id):
        account = self._get_account(account_id)
        return account.get_statement()

    def total_assets(self):
        return sum(
            a.balance for a in self._accounts.values() if a.is_open
        )

    def close_account(self, account_id):
        account = self._accounts.get(account_id)
        if account is None:
            raise AccountNotFoundError(f"Account {account_id} not found")
        account.close()
