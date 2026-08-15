from decimal import Decimal
from datetime import datetime
from typing import Optional
from .models import TransactionRecord
from .validation import validate_account_exists


class Audit:
    def __init__(self):
        self._records: dict[int, list[TransactionRecord]] = {}
        self._all_records: list[TransactionRecord] = []
        self._next_txn_id: int = 1

    def append(
        self,
        account_id: int,
        kind: str,
        amount: Decimal,
        balance_after: Decimal,
        description: str,
        idempotency_key: Optional[str] = None,
    ) -> TransactionRecord:
        record = TransactionRecord(
            txn_id=self._next_txn_id,
            account_id=account_id,
            kind=kind,
            amount=amount,
            balance_after=balance_after,
            timestamp=datetime.utcnow(),
            description=description,
            idempotency_key=idempotency_key,
        )
        if account_id not in self._records:
            self._records[account_id] = []
        self._records[account_id].append(record)
        self._all_records.append(record)
        self._next_txn_id += 1
        return record

    def history(self, account_id: int) -> list[TransactionRecord]:
        validate_account_exists(self._records, account_id)
        return list(self._records[account_id])
