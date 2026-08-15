# Bank Package Specification

## Overview

A real financial system implementing an in-memory multi-account banking service with correctness, validation, limits, interest, statements, and complete audit trails.

## Data Model

### Account
- `account_id`: Unique integer identifier, auto-incremented
- `owner`: String name of the account owner
- `kind`: Enum 'checking' or 'savings'
- `balance`: Decimal representing current account balance (0 or more)
- `withdraw_limit`: Daily withdrawal limit (default None/unlimited)

### Transaction
- `transaction_id`: Unique integer identifier, auto-incremented
- `account_id`: Target account identifier
- `amount`: Decimal, positive for deposits/withdrawals/transfers, negative for withdrawals/transfers
- `transaction_type`: Enum 'deposit', 'withdraw', 'transfer_in', 'transfer_out', 'interest_accrual'
- `timestamp`: DateTime of when transaction occurred
- `metadata`: Additional context (e.g., transfer source ID, rate for interest)

### Audit Trail
- All operations logged in chronological order
- Each transaction record tracks changes
- System maintains complete, immutable history

## Public Operations

### `open_account(owner, kind='checking')`
**Purpose**: Create a new bank account
- Parameters:
  - `owner`: Account owner's name (string, non-empty)
  - `kind`: Account type, 'checking' or 'savings' (default 'checking')
- Returns: New `account_id`
- Validations:
  - owner must be a non-empty string
  - kind must be 'checking' or 'savings'
- Raises:
  - ValueError if owner is empty or kind is invalid

### `deposit(account_id, amount)`
**Purpose**: Add funds to an account
- Parameters:
  - `account_id`: Target account identifier
  - `amount`: Amount to deposit (decimal, >0)
- Returns: None
- Validations:
  - Account exists
  - amount > 0
  - amount is a positive number
- Raises:
  - KeyError if account_id doesn't exist
  - ValueError if amount <= 0 or not a number

### `withdraw(account_id, amount)`
**Purpose**: Remove funds from an account
- Parameters:
  - `account_id`: Source account identifier
  - `amount`: Amount to withdraw (decimal, >0)
- Returns: None
- Validations:
  - Account exists
  - amount > 0
  - Sufficient funds available
  - Daily withdraw limit (if set)
- Raises:
  - KeyError if account_id doesn't exist
  - ValueError if amount <= 0 or insufficient funds
  - ValueError if daily withdraw limit exceeded

### `balance(account_id)`
**Purpose**: Check account balance
- Parameters:
  - `account_id`: Account identifier
- Returns: Current balance (decimal)
- Validations:
  - Account exists
- Raises:
  - KeyError if account_id doesn't exist

### `transfer(from_id, to_id, amount, idempotency_key=None)`
**Purpose**: Move funds between accounts
- Parameters:
  - `from_id`: Source account identifier
  - `to_id`: Target account identifier
  - `amount`: Amount to transfer (decimal, >0)
  - `idempotency_key`: Optional key for idempotent transfers
- Returns: Transaction identifier
- Validations:
  - Both accounts exist
  - from_id != to_id
  - amount > 0
  - Sufficient funds in source account
  - Daily withdraw limits (if set)
- Raises:
  - KeyError if either account doesn't exist
  - ValueError if amount <= 0 or insufficient funds

### `history(account_id)`
**Purpose**: Get transaction history
- Parameters:
  - `account_id`: Account identifier
- Returns: List of transaction records in chronological order
- Validations:
  - Account exists
- Raises:
  - KeyError if account_id doesn't exist

### `set_daily_withdraw_limit(account_id, limit)`
**Purpose**: Set daily withdrawal limit for an account
- Parameters:
  - `account_id`: Account identifier
  - `limit`: Daily withdrawal limit (non-negative number)
- Returns: None
- Validations:
  - Account exists
  - limit >= 0
- Raises:
  - KeyError if account_id doesn't exist
  - ValueError if limit < 0

### `accrue_interest(account_id, rate)`
**Purpose**: Calculate and add interest to a savings account
- Parameters:
  - `account_id`: Account identifier
  - `rate`: Interest rate as a decimal (e.g., 0.01 for 1%)
- Returns: Interest amount credited
- Validations:
  - Account exists
  - Account is a 'savings' account
  - rate >= 0
- Raises:
  - KeyError if account_id doesn't exist
  - ValueError if not a savings account or rate < 0

### `statement(account_id)`
**Purpose**: Generate account statement
- Parameters:
  - `account_id`: Account identifier
- Returns: Dictionary with keys:
  - `opening`: Opening balance (decimal)
  - `closing`: Closing balance (decimal)
  - `transactions`: List of transactions in chronological order
- Validations:
  - Account exists
- Raises:
  - KeyError if account_id doesn't exist

### `total_assets()`
**Purpose**: Get total assets across all accounts
- Parameters: None
- Returns: Sum of all account balances (decimal)
- Validations: None
- Raises: None

### `close_account(account_id)`
**Purpose**: Close an account
- Parameters:
  - `account_id`: Account identifier
- Returns: None
- Validations:
  - Account exists
  - Balance is exactly 0
- Raises:
  - KeyError if account_id doesn't exist
  - ValueError if balance != 0

## Edge Cases

1. **Zero Balance Withdrawals**: Account must have balance > 0 to withdraw
2. **Negative Amounts**: All amount parameters must be positive numbers
3. **Non-existent Accounts**: All operations require valid account_id
4. **Account Closure**: Only possible with zero balance
5. **Same Account Transfer**: Cannot transfer to/from the same account
6. **Daily Withdraw Limits**: Must check before each withdrawal
7. **Interest Only on Savings**: accrue_interest only works for savings accounts
8. **Idempotency**: Multiple transfers with same key create same result

## Failure Modes

1. **Domain Errors**:
   - KeyError: Invalid account_id
   - ValueError: Invalid parameters, insufficient funds, closed account

2. **System Errors**:
   - out of memory if system runs out of resources

## Module Interaction

### `bank.py`
- Main Bank class orchestrating all operations
- Coordinates with other modules
- Provides public API interface

### `account.py`
- Account data model
- Account state management
- Validation of account operations

### `transaction.py`
- Transaction creation and management
- Historical record keeping
- Transfer operation handling

### `validation.py`
- Parameter validation
- Business rule validation
- Error handling and messaging

### `storage.py`
- In-memory storage of accounts and transactions
- ACID compliance for transactions
- Concurrency handling (thread-safe)

## Design Principles

1. **Correctness**: Accurate financial calculations, no data corruption
2. **Validation**: Comprehensive input and business rule validation
3. **Audit Trail**: Complete, immutable record of all transactions
4. **Performance**: Efficient operations for common use cases
5. **Thread Safety**: Safe for concurrent operations
6. **Error Handling**: Clear, specific error messages
7. **Type Safety**: Proper type hints and validation
8. **Memory Management**: Proper cleanup on account closure
