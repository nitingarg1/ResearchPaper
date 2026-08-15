from typing import Dict
from .exceptions import InvalidAccountError
from .models import Account

class InterestService:
    @staticmethod
    def accrue(account: Account, rate: float) -> None:
        if rate < 0:
            raise InvalidAccountError(f"Interest rate must be positive, got {rate}")

        interest = account.balance * rate
        account.balance += interest
        account.deposit(interest)