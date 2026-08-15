class BankError(Exception):
    pass


class AccountNotFoundError(BankError):
    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f'Account {account_id!r} not found')


class AccountClosedError(BankError):
    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f'Account {account_id!r} is closed')


class InsufficientFundsError(BankError):
    def __init__(self, account_id: str, requested, available) -> None:
        self.account_id = account_id
        self.requested = requested
        self.available = available
        super().__init__(
            f'Insufficient funds in account {account_id!r}: '
            f'requested {requested}, available {available}'
        )


class DailyLimitExceededError(BankError):
    def __init__(self, account_id: str, limit, attempted) -> None:
        self.account_id = account_id
        self.limit = limit
        self.attempted = attempted
        super().__init__(
            f'Daily withdrawal limit {limit} exceeded for account {account_id!r}: '
            f'attempted {attempted}'
        )
