class Account:
    def __init__(self, account_id, owner, kind='checking'):
        self.account_id = account_id
        self.owner = owner
        self.kind = kind
        self.balance = 0.0
        self.daily_withdrawals = 0.0
        self.daily_withdraw_limit = None

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if self.daily_withdraw_limit is not None and self.daily_withdrawals + amount > self.daily_withdraw_limit:
            raise ValueError(f"Daily withdraw limit exceeded for account {self.account_id}")
        self.balance -= amount
        self.daily_withdrawals += amount

    def set_daily_withdraw_limit(self, limit):
        self.daily_withdraw_limit = limit
        if self.daily_withdrawals > limit:
            raise ValueError(f"Cannot set daily withdraw limit below current daily usage")