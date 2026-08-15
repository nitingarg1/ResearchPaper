from dataclasses import dataclass, field
from decimal import Decimal
from typing import List

from .transactions import Transaction


@dataclass
class Account:
    id: str
    owner: str
    kind: str
    balance: Decimal
    opened_at: str
    closed: bool = False
    transactions: List[Transaction] = field(default_factory=list)
    daily_withdraw_limit: Decimal = Decimal("0.00")
    # track withdrawn amount per-day keyed by date string
    _withdrawn_today: dict = field(default_factory=dict)

    def record(self, tx: Transaction):
        self.transactions.append(tx)
        self.balance = tx.balance_after
