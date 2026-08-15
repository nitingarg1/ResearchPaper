import uuid
import re

class FinancialValidator:
    def validate_open_account(self, owner, kind):
        if not owner or not isinstance(owner, str):
            raise ValueError("Owner name must be a non-empty string")
        if kind not in ['checking', 'savings']:
            raise ValueError("Account kind must be 'checking' or 'savings'")

    def generate_account_id(self):
        return str(uuid.uuid4())

    def validate_account_exists(self, account_id, accounts_dict):
        if account_id not in accounts_dict:
            raise ValueError(f"Account {account_id} does not exist")

    def validate_positive_amount(self, amount):
        if not isinstance(amount, (int, float)):
            raise ValueError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be positive")

    def validate_unique_idempotency_key(self, idempotency_key, transactions):
        for txn in transactions:
            if hasattr(txn, 'metadata') and txn.metadata.get('idempotency_key') == idempotency_key:
                raise ValueError(f"Idempotency key {idempotency_key} already used")

    def validate_daily_withdraw_limit(self, limit):
        if not isinstance(limit, (int, float)):
            raise ValueError("Daily withdraw limit must be a number")
        if limit <= 0:
            raise ValueError("Daily withdraw limit must be positive")

    def validate_savings_account(self, kind):
        if kind != 'savings':
            raise ValueError("Interest can only be accrued on savings accounts")

    def validate_interest_rate(self, rate):
        if not isinstance(rate, (int, float)):
            raise ValueError("Interest rate must be a number")
        if rate < 0:
            raise ValueError("Interest rate cannot be negative")

    def generate_transaction_id(self):
        return str(uuid.uuid4())

    def validate_zero_balance(self, balance):
        if not abs(balance) < 0.01:
            raise ValueError("Account cannot be closed with non-zero balance")