#Bank

A real-time, in-memory multi-account banking service with complete audit trail and financial validations.

## API

```python
from bank import Bank

bank = Bank()

# Open a new account
account_id = bank.open_account(owner, kind='checking')
account_id = bank.open_account(owner, kind='savings')

# Banking operations
bank.deposit(account_id, amount)
bank.withdraw(account_id, amount)
bank.balance(account_id)
bank.transfer(from_id, to_id, amount, idempotency_key=None)
bank.history(account_id)
bank.set_daily_withdraw_limit(account_id, limit)
bank.accrue_interest(account_id, rate)
bank.statement(account_id)
bank.total_assets()
bank.close_account(account_id)
```

## Features

- **Validation**: Full validation for all operations
- **Security**: Multi-account support with daily withdrawal limits
- **Interest**: Interest accrual for savings accounts
- **Audit Trail**: Complete transaction history with timestamps
- **Statements**: Comprehensive account statements
- **Resources**: Efficient in-memory storage
- **Error Handling**: Custom exception types for all error scenarios

## Usage Example

```python
from bank import Bank

bank = Bank()

# Open accounts
alice_account = bank.open_account("Alice", kind="checking")
bob_account = bank.open_account("Bob", kind="savings")

# Basic operations
bank.deposit(alice_account, 1000)
bank.withdraw(alice_account, 100)

# Transfer
bank.transfer(alice_account, bob_account, 500)

# Interest accumulation
bank.accrue_interest(bob_account, 0.05)

# Daily limits
bank.set_daily_withdraw_limit(alice_account, 1000)

# View statements
alice_statement = bank.statement(alice_account)
bob_statement = bank.statement(bob_account)

# Total assets
bank.total_assets()

# Close account
bank.close_account(bob_account)
```

## Error Types

The module defines these exception types for better error handling:

- `ValidationError`: Thrown on invalid inputs or operation violations
- `AccountNotFoundError`: Thrown when an account doesn't exist
- `InsufficientFundsError`: Thrown when account lacks required balance

## Packages

The package is organized into these Python modules:

- `__init__.py`: Package initialization and version
- `errors.py`: Custom exception classes
- `models.py`: Data structures for accounts and transactions
- `service.py`: Core banking logic and service implementation
