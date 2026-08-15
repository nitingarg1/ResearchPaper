"""Account models for bank accounts."""

from dataclasses import dataclass


@dataclass
class Account:
    """Represents a bank account."""

    id: str
    owner: str
    kind: str
    _balance: float = 0.0
    _daily_withdraw_limit: float = float("inf")
    _daily_withdrawn: float = 0.0

    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount

    def withdraw(self, amount: float) -> bool:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")

        if amount > self._balance:
            return False

        if amount > self._daily_withdraw_limit - self._daily_withdrawn:
            raise ValueError(f"Withdrawal exceeds daily limit of {self._daily_withdraw_limit}")

        self._balance -= amount
        self._daily_withdrawn += amount
        return True

    def set_daily_withdraw_limit(self, limit: float):
        if limit < 0:
            raise ValueError("Limit must be non-negative")
        self._daily_withdraw_limit = limit
