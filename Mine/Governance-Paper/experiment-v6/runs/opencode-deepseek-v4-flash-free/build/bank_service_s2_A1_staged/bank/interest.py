from decimal import Decimal, ROUND_HALF_EVEN
from .validation import validate_account_id, validate_rate
from .errors import UnsupportedOperationError


class Interest:
    def __init__(self, engine, audit):
        self._engine = engine
        self._audit = audit

    def accrue_interest(self, account_id: int, rate) -> Decimal:
        account = validate_account_id(self._engine._accounts, account_id, require_open=True)
        if account.kind != "savings":
            raise UnsupportedOperationError(
                f"Interest can only be accrued on savings accounts, got {account.kind!r}"
            )
        rate = validate_rate(rate)
        interest = (account.balance * rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN
        )
        if interest <= 0:
            return Decimal("0.00")
        account.balance = (
            (account.balance + interest).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_EVEN
            )
        )
        if self._audit:
            self._audit.append(
                account_id=account_id,
                kind="interest",
                amount=interest,
                balance_after=account.balance,
                description=f"Interest accrued at rate {rate}",
            )
        return interest
