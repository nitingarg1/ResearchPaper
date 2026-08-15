from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal

from bank._account import Account


class StatementBuilder:
    @staticmethod
    def build(
        account: Account,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> dict:
        if from_date is None and to_date is None:
            txns_in_range = list(account.transactions)
            if not txns_in_range:
                return StatementBuilder._empty(account)
            opening = Decimal('0.00')
            closing = txns_in_range[-1].balance_after
        else:
            txns_in_range = [
                t for t in account.transactions
                if (from_date is None or t.timestamp.date() >= from_date)
                and (to_date is None or t.timestamp.date() <= to_date)
            ]
            if not txns_in_range:
                return StatementBuilder._empty(account)

            before_range = [
                t for t in account.transactions
                if from_date is None or t.timestamp.date() < from_date
            ]
            if not before_range:
                opening = Decimal('0.00')
            else:
                opening = before_range[-1].balance_after

            closing = txns_in_range[-1].balance_after

        total_deposits = sum(
            (t.amount for t in txns_in_range if t.type in ('deposit', 'transfer_in')),
            Decimal('0.00'),
        )
        total_withdrawals = sum(
            (t.amount for t in txns_in_range if t.type in ('withdrawal', 'transfer_out')),
            Decimal('0.00'),
        )
        interest_earned = sum(
            (t.amount for t in txns_in_range if t.type == 'interest'),
            Decimal('0.00'),
        )

        return {
            'account_id': account.account_id,
            'owner': account.owner,
            'kind': account.kind,
            'from_date': from_date,
            'to_date': to_date,
            'opening_balance': opening,
            'closing_balance': closing,
            'transactions': list(txns_in_range),
            'total_deposits': total_deposits,
            'total_withdrawals': total_withdrawals,
            'interest_earned': interest_earned,
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }

    @staticmethod
    def _empty(account: Account) -> dict:
        return {
            'account_id': account.account_id,
            'owner': account.owner,
            'kind': account.kind,
            'from_date': None,
            'to_date': None,
            'opening_balance': account.balance,
            'closing_balance': account.balance,
            'transactions': [],
            'total_deposits': Decimal('0.00'),
            'total_withdrawals': Decimal('0.00'),
            'interest_earned': Decimal('0.00'),
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }
