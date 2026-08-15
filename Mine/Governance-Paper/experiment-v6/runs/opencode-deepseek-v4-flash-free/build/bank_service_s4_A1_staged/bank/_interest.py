from __future__ import annotations

from datetime import datetime, timezone
from decimal import ROUND_HALF_EVEN, Decimal

from bank._account import Account, Transaction


class InterestAccrualEngine:
    @staticmethod
    def compute_interest(
        account: Account,
        rate: Decimal,
        transaction_id: str,
    ) -> Transaction:
        interest = (account.balance * rate).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_EVEN,
        )
        balance_after = account.balance + interest

        return Transaction(
            transaction_id=transaction_id,
            account_id=account.account_id,
            type='interest',
            amount=interest,
            balance_before=account.balance,
            balance_after=balance_after,
            timestamp=datetime.now(timezone.utc),
            counterparty_id=None,
            idempotency_key=None,
        )
