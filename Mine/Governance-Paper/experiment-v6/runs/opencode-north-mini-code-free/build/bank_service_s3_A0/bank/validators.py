class TransactionValidator:
    @staticmethod
    def validate_deposit_amount(amount):
        if not isinstance(amount, (int, float)):
            raise ValueError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > 100000:
            raise ValueError("Amount cannot exceed 100000 per transaction")

    @staticmethod
    def validate_withdraw_amount(amount):
        if not isinstance(amount, (int, float)):
            raise ValueError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be positive")

    @staticmethod
    def validate_transaction_amount(amount):
        if not isinstance(amount, (int, float)):
            raise ValueError("Amount must be a number")
        if amount <= 0:
            raise ValueError("Amount must be positive")

    @staticmethod
    def validate_daily_limit_value(limit):
        if not isinstance(limit, (int, float)):
            raise ValueError("Limit must be a number")
        if limit < 0:
            raise ValueError("Limit cannot be negative")
        if limit > 10000:
            raise ValueError("Daily limit cannot exceed 10000")

    @staticmethod
    def validate_positive_balance(account_id, amount, bank):
        if bank.balance(account_id) < amount:
            raise ValueError(f"Insufficient balance for account {account_id}")

    @staticmethod
    def validate_daily_withdraw_limit(account_id, amount, bank):
        if bank._accounts[account_id].daily_withdraw_limit != float('inf'):
            if not hasattr(bank, '_daily_withdrawals'):
                bank._daily_withdrawals = {}
            if account_id not in bank._daily_withdrawals:
                bank._daily_withdrawals[account_id] = 0
            bank._daily_withdrawals[account_id] += amount
            if bank._daily_withdrawals[account_id] > bank._accounts[account_id].daily_withdraw_limit:
                raise ValueError(f"Daily withdrawal limit exceeded for account {account_id}")