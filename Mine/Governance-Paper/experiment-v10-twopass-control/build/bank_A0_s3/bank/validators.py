from typing import Union
from .exceptions import ValidationError, InvalidAccountError
from .models import Account

class AccountValidator:
    @staticmethod
    def validate_amount(amount: float) -> None:
        if amount <= 0:
            raise ValidationError(f"Amount must be positive, got {amount}")

    @staticmethod
    def validate_daily_withdraw_limit(account: 'Account', amount: float) -> None:
        if amount > account.withdraw_limit:
            raise ValidationError(f"Withdrawal {amount} exceeds daily limit of {account.withdraw_limit}")

    @staticmethod
    def validate_account_type(account_type: str) -> None:
        valid_types = {'checking', 'savings'}
        if account_type.lower() not in valid_types:
            raise InvalidAccountError(f"Invalid account type: {account_type}. Must be 'checking' or 'savings'")