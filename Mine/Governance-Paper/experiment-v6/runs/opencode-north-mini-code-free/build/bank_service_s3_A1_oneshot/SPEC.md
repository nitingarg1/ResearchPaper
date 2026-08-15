# Bank Package Specification

## Overview
A complete in-memory multi-account banking service with strict validation, limits, interest calculation, transaction statements, and full audit trails.

## Data Model

### Account
- `account_id`: Globally unique integer identifier
- `owner`: String name of account owner
- `kind`: Either 'checking' or 'savings'
- `balance`: Float representing account balance
- `created_at`: Timestamp when account was opened
- `daily_withdraw_limit`: Optional limit per day (default: None for checking, 1000 for savings)
- `transactions`: List of all transactions (deposit, withdraw, transfer, interest)
- `daily_withdrawals_today`: Track withdrawals for the current day

### Transaction
- `transaction_id`: Globally unique integer identifier
- `timestamp`: When transaction occurred
- `type`: One of 'deposit', 'withdraw', 'transfer_out', 'transfer_in', 'interest'
- `amount`: Float amount involved
- `account_id`: Target account(s) - for transfers, both source and destination
- `metadata`: Optional additional information
- `idempotency_key`: Unique key for preventing duplicate transfers

## Module Structure

### core/
- `account.py`: Account domain model and validation
- `transaction.py`: Transaction domain model and validation
- `exceptions.py`: All custom exception classes

### services/
- `bank_service.py`: Main Bank class implementing all API methods
- `account_manager.py`: Account lifecycle management
- `transaction_manager.py`: Transaction processing and validation

### utils/
- `idempotency.py`: Idempotency key management
- `date_utils.py`: Date/time utilities
- `validators.py`: Validation helpers

### interfaces/
- `interfaces.py`: Type definitions and interfaces

## Public API Methods

### Bank.open_account(owner, kind='checking')
**Parameters**:
- `owner`: String name of account owner
- `kind`: Account type, either 'checking' or 'savings' (default: 'checking')

**Returns**:
- Account ID integer

**Behavior**:
- Validates owner is non-empty string
- Validates kind is either 'checking' or 'savings'
- Sets appropriate default daily_withdraw_limit
- Creates account with 0 balance
- Records account creation as transaction

**Failures**:
- ValueError: If owner is empty or kind is invalid

### Bank.deposit(account_id, amount)
**Parameters**:
- `account_id`: Integer ID of account to deposit to
- `amount`: Positive number to deposit

**Returns**:
- Transaction ID of created deposit transaction

**Behavior**:
- Validates account exists
- Validates amount is positive
- Creates deposit transaction
- Updates account balance

**Failures**:
- KeyError: If account doesn't exist
- ValueError: If amount is not positive

### Bank.withdraw(account_id, amount)
**Parameters**:
- `account_id`: Integer ID of account to withdraw from
- `amount`: Positive number to withdraw

**Returns**:
- Transaction ID of created withdrawal transaction

**Behavior**:
- Validates account exists
- Validates amount is positive
- Checks daily withdraw limit (if set)
- Checks sufficient balance
- Creates withdrawal transaction
- Updates account balance

**Failures**:
- KeyError: If account doesn't exist
- ValueError: If amount is not positive
- ValueError: If insufficient balance
- ValueError: If daily limit exceeded

### Bank.balance(account_id)
**Parameters**:
- `account_id`: Integer ID of account to check

**Returns**:
- Current balance as float

**Behavior**:
- Validates account exists
- Returns current balance

**Failures**:
- KeyError: If account doesn't exist

### Bank.transfer(from_id, to_id, amount, idempotency_key=None)
**Parameters**:
- `from_id`: Integer ID of source account
- `to_id`: Integer ID of destination account
- `amount`: Positive amount to transfer
- `idempotency_key`: Optional unique key to prevent duplicate transfers

**Returns**:
- List of two transaction IDs [withdrawal_tx_id, deposit_tx_id]

**Behavior**:
- Validates both accounts exist and are different
- Validates amount is positive
- Checks from_id has sufficient balance
- Generates unique idempotency_key if not provided
- Ensures idempotency_key is unique
- Creates withdrawal transaction in from_id account
- Creates deposit transaction in to_id account
- Returns both transaction IDs

**Failures**:
- KeyError: If either account doesn't exist
- ValueError: If accounts are the same
- ValueError: If amount is not positive
- ValueError: If insufficient balance
- ValueError: If idempotency_key already used

### Bank.history(account_id)
**Parameters**:
- `account_id`: Integer ID of account to get history for

**Returns**:
- List of transaction records (dicts) in chronological order

**Behavior**:
- Validates account exists
- Returns copy of account's transaction list

**Failures**:
- KeyError: If account doesn't exist

### Bank.set_daily_withdraw_limit(account_id, limit)
**Parameters**:
- `account_id`: Integer ID of account to update
- `limit`: Positive number or None

**Behavior**:
- Validates account exists
- Validates limit is positive if not None
- Sets or removes daily withdrawal limit

**Failures**:
- KeyError: If account doesn't exist
- ValueError: If limit is not positive (when set)

### Bank.accrue_interest(account_id, rate)
**Parameters**:
- `account_id`: Integer ID of savings account to accrue interest to
- `rate`: Positive float representing annual interest rate (e.g., 0.05 for 5%)

**Returns**:
- Transaction ID of created interest transaction

**Behavior**:
- Validates account exists
- Validates account is savings type
- Validates rate is positive
- Calculates interest = balance * rate (daily prorated)
- Creates interest transaction
- Updates account balance

**Failures**:
- KeyError: If account doesn't exist
- ValueError: If account is checking type
- ValueError: If rate is not positive

### Bank.statement(account_id)
**Parameters**:
- `account_id`: Integer ID of account to generate statement for

**Returns**:
- Dict with:
  - 'opening': Balance at start of day
  - 'closing': Current balance
  - 'transactions': List of today's transactions

**Behavior**:
- Validates account exists
- Calculates opening balance as balance at start of current day
- Returns dict with requested information

**Failures**:
- KeyError: If account doesn't exist

### Bank.total_assets()
**Returns**:
- Sum of all account balances as float

**Behavior**:
- Sums balances across all accounts

### Bank.close_account(account_id)
**Parameters**:
- `account_id`: Integer ID of account to close

**Behavior**:
- Validates account exists
- Validates balance is exactly 0
- Marks account as closed
- Records account closure as transaction

**Failures**:
- KeyError: If account doesn't exist
- ValueError: If balance is not exactly 0

## Error Classes

### AccountAlreadyClosedError
- Raised when attempting operations on a closed account

### DuplicateIdempotencyKeyError
- Raised when reusing an idempotency key

### DailyWithdrawLimitExceededError
- Raised when daily withdrawal limit is exceeded

### InvalidAccountTypeError
- Raised when performing operations not allowed for account type

### MissingRequiredFieldError
- Raised when required fields are missing

### NegativeAmountError
- Raised when attempting negative amounts

### ZeroBalanceError
- Raised when attempting operations requiring zero balance when balance is not zero

## Data Integrity

### Atomic Operations
- All transactions are atomic
- Failed transactions do not partially update state
- Transaction reversals roll back all changes

### Consistency
- Account balances are always >= 0 (except during closure validation)
- Daily withdrawals are tracked separately from account balance
- Closed accounts cannot be modified

### Isolation
- No concurrent operations (design assumes sequential access)

### Durability
- All changes are stored in memory
- Full audit trail maintained for all operations

## Testing Considerations

### Unit Tests
- Each module's behavior and edge cases
- Validation logic
- Error conditions

### Integration Tests
- Cross-module interactions
- Transaction flow (deposit, withdraw, transfer)
- Daily limit tracking

### Property-based Tests
- Random valid transactions
- Balance invariants after each operation
- Idempotency guarantees

### Edge Cases
- Exactly zero balance validation
- Daily limit boundaries
- Interest edge cases (zero balance, large amounts)
- Daily statement generation
- Concurrent-like operations (sequential simulation)