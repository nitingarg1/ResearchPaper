from dataclasses import dataclass, asdict
from decimal import Decimal
from typing import Optional


@dataclass
class Transaction:
    id: str
    type: str  # deposit, withdraw, transfer_in, transfer_out, interest, open, close
    amount: Decimal
    balance_after: Decimal
    timestamp: str
    related_account: Optional[str] = None
    metadata: Optional[dict] = None

    def to_dict(self):
        d = asdict(self)
        # Convert Decimal to string for serialization
        d["amount"] = str(self.amount)
        d["balance_after"] = str(self.balance_after)
        return d
