from decimal import Decimal
from .validation import validate_account_id
from .errors import AccountClosedError, AccountNotEmptyError


class Close:
    def __init__(self, engine, audit):
        self._engine = engine
        self._audit = audit

    def close_account(self, account_id: int) -> None:
        account = validate_account_id(
            self._engine._accounts, account_id, require_open=False
        )
        if not account.is_open:
            raise AccountClosedError(
                f"Account {account_id} is already closed"
            )
        if account.balance != 0:
            raise AccountNotEmptyError(
                f"Cannot close account {account_id} with non-zero balance {account.balance}"
            )
        account.is_open = False
        if self._audit:
            self._audit.append(
                account_id=account_id,
                kind="closure",
                amount=Decimal("0.00"),
                balance_after=Decimal("0.00"),
                description="Account closed",
            )
