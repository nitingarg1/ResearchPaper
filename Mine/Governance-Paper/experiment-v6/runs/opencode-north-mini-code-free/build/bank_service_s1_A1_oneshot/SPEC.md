# Bank System Specification

## Overview

A robust in-memory multi-account banking service with complete audit trails, validation, limits, and interest calculations. The system must be production-ready with careful attention to correctness, security, and comprehensive error handling.

## Data Model

### Account Types
- **checking**: Standard checking account with daily withdrawal limits
- **savings**: Interest-bearing account with no daily withdrawal limits (by default)

### Account Structure
Each account is uniquely identified by an auto-incremented integer ID and contains:
- Owner name
- Balance (MoneyDecimal - supports precise financial calculations)
- Account type
- Daily withdrawal limit
- Transaction history (immutable, in chronological order)
- Last withdrawal date (for daily limit tracking)

### Transaction Records
Each transaction contains:
- Timestamp (datetime)
- Type (deposit, withdraw, transfer, interest)
- Amount (MoneyDecimal)
- Balance after transaction
- From account ID (for transfers)
- To account ID (for transfers)
- Idempotency key (optional, for transfer deduplication)
- Additional metadata

### System State
- Collection of all accounts indexed by ID
- Sequence counter for account ID generation
- Transaction sequence counter for audit trail

## Public Operations

### 1. open_account(owner, kind='checking')
Creates a new account with the specified owner and account type.

**Parameters:**
- owner: string, non-empty name of account owner
- kind: string, either 'checking' or 'savings' (case-sensitive)

**Returns:**
- Account ID (positive integer)

**Constraints:**
- Owner must be non-empty string
- Kind must be either 'checking' or 'savings'

**Initial State:**
- Balance: 0
- Daily withdrawal limit: $1000 for checking, no limit for savings
- Transaction history: empty

### 2. deposit(account_id, amount)
Adds funds to an existing account.

**Parameters:**
- account_id: integer, ID of existing account
- amount: numeric or string, positive monetary amount

**Returns:**
- New balance after deposit

**Constraints:**
- Account must exist
- Amount must be positive (> 0)
- Amount must be numeric

### 3. withdraw(account_id, amount)
Removes funds from an existing account.

**Parameters:**
- account_id: integer, ID of existing account
- amount: numeric or string, positive monetary amount

**Returns:**
- New balance after withdrawal

**Constraints:**
- Account must exist
- Amount must be positive (> 0)
- Account must have sufficient funds (balance >= amount)
- Account must not exceed daily withdrawal limit

### 4. balance(account_id) -> current balance
Retrieves the current balance of an account.

**Parameters:**
- account_id: integer, ID of existing account

**Returns:**
- Current balance as numeric

**Constraints:**
- Account must exist

### 5. transfer(from_id, to_id, amount, idempotency_key=None)
Transfers funds from one account to another.

**Parameters:**
- from_id: integer, ID of source account
- to_id: integer, ID of destination account
- amount: numeric or string, positive monetary amount
- idempotency_key: string, optional key to prevent duplicate transfers

**Returns:**
- New balances (from_balance, to_balance) as tuple

**Constraints:**
- from_id and to_id must exist
- They must be different accounts
- from_id must have sufficient funds
- Must not exceed from_id's daily withdrawal limit
- If idempotency_key is provided, the same amount/from_id/to_id combination cannot have been transferred before

### 6. history(account_id) -> list of transaction records
Returns the complete transaction history for an account.

**Parameters:**
- account_id: integer, ID of existing account

**Returns:**
- List of transaction records sorted by timestamp (newest last)

**Transaction Record Structure:**
```python
{
    'timestamp': datetime,
    'type': 'deposit' | 'withdraw' | 'transfer' | 'interest',
    'amount': numeric,
    'balance_after': numeric,
    'from_account': integer | None,
    'to_account': integer | None,
    'idempotency_key': string | None,
}
```

**Constraints:**
- Account must exist
- Returns empty list if no transactions

### 7. set_daily_withdraw_limit(account_id, limit)
Sets the daily withdrawal limit for an account.

**Parameters:**
- account_id: integer, ID of existing account
- limit: numeric or string, non-negative amount

**Constraints:**
- Account must exist
- Limit must be non-negative (>= 0)
- Limit must be numeric

### 8. accrue_interest(account_id, rate)
Adds interest to a savings account based on balance.

**Parameters:**
- account_id: integer, ID of existing savings account
- rate: numeric or string, interest rate (e.g., 0.05 for 5%)

**Returns:**
- New balance after interest accrual

**Constraints:**
- Account must exist
- Account must be of type 'savings'
- Rate must be non-negative (>= 0)
- Rate must be numeric

### 9. statement(account_id) -> dict
Generates a complete account statement.

**Parameters:**
- account_id: integer, ID of existing account

**Returns:**
```python
{
    'opening': numeric,  # Balance at first transaction
    'closing': numeric,  # Balance at last transaction (may be current if no recent txns)
    'transactions': list,  # Same format as history()
}
```

**Constraints:**
- Account must exist
- If no transactions, opening == closing == current balance

### 10. total_assets() -> sum of all account balances
Calculates total value of all accounts in the system.

**Returns:**
- Sum of all account balances

### 11. close_account(account_id)
Closes an account when balance is exactly zero.

**Parameters:**
- account_id: integer, ID of existing account

**Constraints:**
- Account must exist
- Account must be of type 'checking'
- Balance must be exactly 0 (no rounding errors)

## Edge Cases and Failure Modes

### Invalid Parameters
- Non-existent account IDs
- Invalid owner names (empty strings, None)
- Invalid account types (not 'checking' or 'savings')
- Non-numeric amounts
- Negative or zero amounts for deposit, withdraw, transfer

### Validation Failures
- Insufficient funds for withdrawals or transfers
- Daily withdrawal limit exceeded
- Interest accrual on checking accounts
- Transfer between same accounts
- Duplicate transfers with idempotency keys

### Rounding and Precision
- All monetary calculations must use Decimal for precision
- Avoid floating-point arithmetic due to rounding errors
- Round final outputs to 2 decimal places

### Concurrency Considerations
- Sequential operations only (no true concurrency)
- Operations are atomic within a single method call

### Resource Management
- No external persistence (all data in RAM)
- Memory leaks avoided when accounts are closed
- Transaction history grows indefinitely (caller responsibility)

## Module Architecture

### bank/__init__.py
- Public API exports
- Bank class definition

### bank/exceptions.py
- Custom exception hierarchy for different error types

### bank/models.py
- Data model classes (Account, Transaction)
- Domain models and validation logic

### bank/types.py
- Type definitions (aliases for clarity)

### bank/audit.py
- Transaction logging and audit trail management

### bank/limits.py
- Daily withdrawal limit tracking and validation

### bank/interest.py
- Interest calculation logic

### bank/validator.py
- Input validation for all operations

### bank/persistence.py
- In-memory account storage management

### bank/utils.py
- Utility functions (ID generation, timestamps, etc.)

### bank/services.py
- Core business logic implementation

### tests/
- Unit tests for all functionality
- Integration tests for complex scenarios
- Edge case and error condition tests

## Error Handling

### Exception Types
- AccountDoesNotExistError
- InvalidAccountTypeError
- InsufficientFundsError
- DailyLimitExceededError
- InvalidAmountError
- UnsupportedOperationError
- DuplicateTransactionError

### Error Messages
- Clear, user-friendly error messages
- Include relevant account IDs and operation details
- Distinguish between client errors and system errors

## Performance Considerations
- Efficient lookup by account ID (dict-based)
- Consider transaction history size for large accounts
- Regular cleanup of old audit logs (caller responsibility)

## Security Considerations
- Input validation for all parameters
- Type safety for monetary values
- Immutable transaction records for audit trail
- Access control (bank class holds all account access)

## Testing
- Unit tests for each operation
- Property-based tests for invariants
- Integration tests for cross-account operations
- Error condition tests
- Performance benchmarks for large account bases