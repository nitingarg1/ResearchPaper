import uuid


KINDS = frozenset({'checking', 'savings'})


class Account:
    __slots__ = (
        'account_id', 'owner', 'kind', 'balance', 'is_closed',
        'daily_withdraw_limit', 'daily_withdrawn_today',
        'last_withdraw_date', 'transactions',
    )

    def __init__(self, owner, kind):
        if kind not in KINDS:
            raise ValueError(f"Invalid account kind: {kind!r}")
        self.account_id = str(uuid.uuid4())
        self.owner = owner
        self.kind = kind
        self.balance = 0.0
        self.is_closed = False
        self.daily_withdraw_limit = None
        self.daily_withdrawn_today = 0.0
        self.last_withdraw_date = None
        self.transactions = []

    def balance_snapshot(self):
        return self.balance
