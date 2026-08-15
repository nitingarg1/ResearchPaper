from datetime import date, datetime
from decimal import Decimal

from bank.models import Transaction


class Ledger:
    def __init__(self):
        self._transactions: dict[str, list[Transaction]] = {}
        self._daily_withdrawals: dict[tuple[str, date], Decimal] = {}

    def record_transaction(self, transaction: Transaction) -> None:
        account_id = transaction.account_id
        if account_id not in self._transactions:
            self._transactions[account_id] = []
        self._transactions[account_id].append(transaction)

    def get_transactions(self, account_id: str) -> list[Transaction]:
        return list(self._transactions.get(account_id, []))

    def track_withdrawal(
        self, account_id: str, dt: date, amount: Decimal
    ) -> None:
        key = (account_id, dt)
        current = self._daily_withdrawals.get(key, Decimal("0"))
        self._daily_withdrawals[key] = current + amount

    def get_daily_withdrawal_total(
        self, account_id: str, dt: date
    ) -> Decimal:
        return self._daily_withdrawals.get((account_id, dt), Decimal("0"))
