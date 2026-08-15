from decimal import Decimal, ROUND_HALF_EVEN
from .validation import validate_account_id


class Statements:
    def __init__(self, engine, audit):
        self._engine = engine
        self._audit = audit

    def statement(self, account_id: int) -> dict:
        validate_account_id(self._engine._accounts, account_id, require_open=False)
        history = self._audit.history(account_id)
        if not history:
            opening = Decimal("0.00")
        else:
            opening = (history[0].balance_after - history[0].amount).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_EVEN
            )
        closing = history[-1].balance_after if history else Decimal("0.00")
        return {
            "opening": opening,
            "closing": closing,
            "transactions": history,
        }
