from typing import Optional

from bank.models import Account


class AccountRepository:
    def __init__(self):
        self._accounts = {}

    def add(self, account: Account) -> None:
        self._accounts[account.account_id] = account

    def get(self, account_id: str) -> Optional[Account]:
        return self._accounts.get(account_id)

    def update(self, account: Account) -> None:
        self._accounts[account.account_id] = account

    def get_all_active(self) -> list:
        return [a for a in self._accounts.values() if not a.is_closed]
