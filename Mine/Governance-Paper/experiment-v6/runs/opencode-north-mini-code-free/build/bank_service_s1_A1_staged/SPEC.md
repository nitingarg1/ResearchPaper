# Banking System Package Specification

## Overview

A Python package called `bank` that implements an in-memory multi-account banking service. The system provides real financial services with emphasis on correctness, validation, limits, interest accrual, statements, and comprehensive audit trails.

The package is imported via `from bank import Bank` and exposes a top-level class with the following operations:

## Data Model

### Account
- **id**: Unique string identifier (system-generated)
- **owner**: Account holder name (string)
- **kind**: Account type - either 'checking' or 'savings' (string)
- **balance**: Current monetary amount (float, minimum 0)
- **daily_withdraw_limit**: Maximum amount that can be withdrawn per day (float, default 1000)
- **daily_withdrawals**: Dictionary mapping dates (YYYY-MM-DD) to cumulative amount withdrawn that day
- **is_closed**: Boolean indicating if account is closed
- **transactions**: List of transaction records (ordered chronologically)

### Transaction
Each transaction record contains:
- **type**: 'deposit', 'withdraw', 'transfer', 'interest', 'close' (string)
- **timestamp**: ISO 8601 datetime string
- **amount**: Monetary amount (float, positive)
- **account_id**: Account identifier involved
- **counterparty_account_id**: For transfers, the other account involved (string or None)
- **details**: Additional transaction metadata (dict)
- **idempotency_key**: Optional idempotency key for transfer operations

### System-Level Data
- **next_id**: Counter for generating unique account IDs
- **all_accounts**: Dictionary mapping account IDs to Account objects

## System Architecture

The package is organized into multiple modules:

1. **account.py**: Account data model and basic account operations
2. **transactions.py**: Transaction recording and audit trail management
3. **operations.py**: Business logic for deposits, withdrawals, transfers, etc.
4. **validation.py**: Validation rules and business logic checks
5. **bank.py**: Top-level Bank class that orchestrates all operations

## Public API Specification

### `open_account(owner, kind='checking')`

**Parameters**:
- `owner`: String identifying the account owner (required)
- `kind`: Account type, either 'checking' or 'savings' (defaults to 'checking')

**Returns**:
- String account ID for the newly created account

**Validation Rules**:
- owner must be a non-empty string
- kind must be either 'checking' or 'savings'
- Account ID is system-generated using format 'acc_{timestamp}_{sequential}'

**Success Behavior**:
- Creates a new Account with initial balance 0
- Sets daily_withdraw_limit to 1000 for checking, 5000 for savings accounts
- Records initial account creation transaction
- Returns the generated account ID

**Error Conditions**:
- Raises ValueError if owner is not a string or is empty
- Raises ValueError if kind is not 'checking' or 'savings'


### `deposit(account_id, amount)`

**Parameters**:
- `account_id`: Account identifier (required)
- `amount`: Positive amount to deposit (required)

**Returns**:
- None

**Validation Rules**:
- Account must exist and not be closed
- Amount must be a positive float/integer

**Success Behavior**:
- Increases account balance by amount
- Creates deposit transaction record
- Updates daily_withdrawals tracker (reset at day boundary)

**Error Conditions**:
- Raises ValueError if account_id doesn't exist
- Raises ValueError if account is closed
- Raises ValueError if amount is not positive


### `withdraw(account_id, amount)`

**Parameters**:
- `account_id`: Account identifier (required)
- `amount`: Amount to withdraw (required)

**Returns**:
- None

**Validation Rules**:
- Account must exist and not be closed
- Amount must be positive
- Available balance must be >= amount
- Daily withdrawal limit for current day not exceeded

**Success Behavior**:
- Decreases account balance by amount
- Creates withdrawal transaction record
- Adds amount to daily_withdrawals for current date

**Error Conditions**:
- Raises ValueError if account doesn't exist
- Raises ValueError if account is closed
- Raises ValueError if amount is not positive
- Raises ValueError if insufficient funds
- Raises ValueError if daily limit exceeded


### `balance(account_id)`

**Parameters**:
- `account_id`: Account identifier (required)

**Returns**:
- Float representing current account balance

**Validation Rules**:
- Account must exist and not be closed

**Success Behavior**:
- Returns the account's current balance

**Error Conditions**:
- Raises ValueError if account doesn't exist
- Raises ValueError if account is closed


### `transfer(from_id, to_id, amount, idempotency_key=None)`

**Parameters**:
- `from_id`: Source account identifier (required)
- `to_id`: Destination account identifier (required)
- `amount`: Positive amount to transfer (required)
- `idempotency_key`: Optional key to prevent duplicate transfers (optional)

**Returns**:
- None

**Validation Rules**:
- Both accounts must exist and not be closed
- Accounts must be different
- Amount must be positive
- Source account must have sufficient funds
- If idempotency_key is provided, the same transfer with this key must not have been executed

**Success Behavior**:
- Decreases source account balance by amount
- Increases destination account balance by amount
- Creates withdrawal transaction in source account
- Creates deposit transaction in destination account
- Records transferred amount in both accounts' daily trackers
- Stores idempotency_key to prevent duplicate transfers

**Error Conditions**:
- Raises ValueError if from_id or to_id don't exist
- Raises ValueError if either account is closed
- Raises ValueError if from_id == to_id
- Raises ValueError if amount is not positive
- Raises ValueError if insufficient funds in source account
- Raises ValueError if idempotency_key already used (duplicate attempt)


### `history(account_id)`

**Parameters**:
- `account_id`: Account identifier (required)

**Returns**:
- List of transaction records (ordered chronologically), each record is a dictionary with:
  - type
  - timestamp
  - amount
  - account_id
  - counterparty_account_id
  - details
  - idempotency_key

**Validation Rules**:
- Account must exist and not be closed

**Success Behavior**:
- Returns copy of transaction records (not reference)

**Error Conditions**:
- Raises ValueError if account doesn't exist
- Raises ValueError if account is closed


### `set_daily_withdraw_limit(account_id, limit)`

**Parameters**:
- `account_id`: Account identifier (required)
- `limit`: New daily withdrawal limit (required)

**Returns**:
- None

**Validation Rules**:
- Account must exist and not be closed
- Limit must be positive
- If setting lower than 0, and current daily withdrawal for today > new limit, raises error

**Success Behavior**:
- Updates daily_withdraw_limit for the account
- If limit decreases and current day's withdrawal > new limit, resets daily counter to 0

**Error Conditions**:
- Raises ValueError if account doesn't exist
- Raises ValueError if account is closed
- Raises ValueError if limit is not positive
- Raises ValueError if limit is negative and current day's withdrawal exceeds new limit


### `accrue_interest(account_id, rate)`

**Parameters**:
- `account_id`: Account identifier (required)
- `rate`: Interest rate as decimal (e.g., 0.05 for 5%) (required)

**Returns**:
- None

**Validation Rules**:
- Account must exist and not be closed
- Account must be of kind 'savings'
- Rate must be a positive decimal (>= 0)

**Success Behavior**:
- Calculates interest as rate * current balance
- Adds interest amount to account balance
- Creates interest transaction record
- Updates daily_withdrawals tracker

**Error Conditions**:
- Raises ValueError if account doesn't exist
- Raises ValueError if account is closed
- Raises ValueError if account is not savings
- Raises ValueError if rate is not positive


### `statement(account_id)`

**Parameters**:
- `account_id`: Account identifier (required)

**Returns**:
- Dictionary with keys:
  - 'opening': Balance at start of day (current day's opening balance before any withdrawals/deposits)
  - 'closing': Current balance (end of day balance)
  - 'transactions': List of transactions for the day only

**Validation Rules**:
- Account must exist and not be closed
- System should track daily opening balance when first access is made during the day

**Success Behavior**:
- Returns statement dictionary
- May round values to 2 decimal places for currency representation

**Error Conditions**:
- Raises ValueError if account doesn't exist
- Raises ValueError if account is closed


### `total_assets()`

**Parameters**:
- None

**Returns**:
- Float representing sum of all account balances

**Success Behavior**:
- Returns total balance across all accounts
- May cache for performance

**Error Conditions**:
- None


### `close_account(account_id)`

**Parameters**:
- `account_id`: Account identifier (required)

**Returns**:
- None

**Validation Rules**:
- Account must exist
- Account must not be closed
- Account balance must be exactly 0
- Account must not have any transactions from today (daily reset occurred)

**Success Behavior**:
- Marks account as closed
- Creates close account transaction
- Cannot be reversed

**Error Conditions**:
- Raises ValueError if account doesn't exist
- Raises ValueError if account is already closed
- Raises ValueError if balance is not exactly 0
- Raises ValueError if there are unprocessed transactions from today

## Edge Cases and Special Situations

### Daily Withdrawal Limit Handling
- Daily withdrawal limits reset at midnight (00:00)
- If account created at 23:00, first withdrawal at 23:30 counts against the same day's limit
- Setting a lower daily limit when current withdrawal count exceeds new limit resets daily counter to 0

### Interest Accrual
- Interest is only allowed on savings accounts
- Interest calculation uses simple interest (rate * balance), not compounded within the operation
- Interest transactions are recorded separately from deposits/withdrawals

### Transaction Ordering
- All transactions are stored chronologically
- History returns transactions in exact order they were recorded
- Statement filters for day's transactions only

### Balance Precision
- All monetary values should use floating point with two decimal places
- Rounding should be consistent across all operations
- Balance should never be negative (enforced by validation)

### Account Closure
- Accounts can only be closed when balance is exactly 0
- Daily withdrawal limit must be reset to 0 before closure
- A closed account cannot be used for any operations
- Close operations create an irreversible audit trail entry

### Transfer Idempotency
- Idempotency keys prevent duplicate transfers within a 24-hour window
- Same idempotency key cannot be used for different amounts or between different accounts
- After 24 hours, the idempotency key can be safely reused

## Failure Modes

### Validation Failures
- Invalid inputs (negative amounts, non-existent accounts)
- Business rule violations (insufficient funds, daily limits)
- State violations (closed accounts, incorrect balances)

### Concurrency
- Not applicable (in-memory system, single-threaded)

### Data Integrity
- Balance consistency across all operations
- Transaction audit trail completeness
- Idempotency key uniqueness for transfers

### Resource Limits
- Account creation limits (not specified in requirement, but could be added)
- Memory usage (in-memory, so limited by system resources)

## Module Interactions

### account.py
- Defines Account class with core attributes
- Provides methods for balance updates
- Validates account-level rules

### transactions.py
- Manages transaction recording and serialization
- Provides timestamp generation
- Handles audit trail requirements
- Manages idempotency key tracking

### validation.py
- Contains all validation functions
- Centralizes business rule checking
- Provides consistent error messages
- Handles daily limit calculations and resets

### operations.py
- Implements core banking operations
- Orchestrates account and transaction operations
- Applies validation rules before state changes

### bank.py
- Top-level interface
- Coordinates between modules
- Manages account IDs and state
- Provides public API

## Logging and Auditing

- All transactions must be recorded with full details
- Include timestamps for all operations
- Track who performed operations (if user context available)
- Maintain audit trail for regulatory compliance
- Log account creation, modifications, and closures

## Performance Considerations

- Balance look-ups should be O(1)
- Transaction history should support efficient filtering by date
- Daily withdrawals tracking should be efficient
- Total assets calculation should be optimized
- Memory usage should be reasonable for expected scale

## Error Handling

- All validation errors raise ValueError with descriptive messages
- Business logic errors raise appropriate exceptions
- System errors raise appropriate exceptions
- All errors include context about what failed

## Testing Considerations

- Unit tests for each operation
- Integration tests for operations together
- Edge case testing for limits and boundaries
- Error case validation
- Consistency checks (balance invariants)
- Performance benchmarks (if applicable)

## Security Considerations

- In-memory system, no network security concerns
- Access control would be needed for multi-user scenarios
- Transaction integrity and audit trail security
- Data persistence considerations (current is in-memory)

## Future Extensibility

- Modular design allows easy addition of new account types
- Transaction types can be extended
- New validation rules can be added
- External storage integration can be added