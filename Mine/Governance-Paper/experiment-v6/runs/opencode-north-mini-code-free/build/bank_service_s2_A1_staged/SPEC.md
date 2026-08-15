# SPEC.md

## Overview

A complete in-memory multi-account banking service designed for production use with real financial requirements. This specification defines a strict API for banking operations, validation rules, audit trails, and comprehensive error handling.

## Data Model

### Account Types
- **Checking Account**: Standard transaction account with daily withdrawal limits, no interest
- **Savings Account**: Earn interest, subject to daily withdrawal limits (fewer per day than checking), no overdraft protection

### Core Entities

#### Account Structure
```python
{
    'id': str,                 # UUID
    'owner': str,              # Account holder name
    'type': str,               # 'checking' or 'savings'
    'balance': float,          # Decimal precision required
    'created_at': datetime,    # ISO 8601 UTC
    'status': str,             # 'active' or 'closed'
    'daily_withdrawals': int,  # Count of withdrawals today (UTC date)
    'daily_withdrawn': float   # Total amount withdrawn today (UTC date)
}
```

#### Transaction Structure
```python
{
    'id': str,                 # UUID
    'account_id': str,         # Account affected
    'type': str,               # 'deposit', 'withdraw', 'transfer_in', 'transfer_out', 'interest'
    'amount': float,           # Decimal precision required
    'balance_after': float,    # Balance after this transaction
    'timestamp': datetime,     # ISO 8601 UTC
    'metadata': dict           # Additional context (e.g., transfer details, idempotency_key)
}
```

### Internal State
- Accounts: dict[str, Account]
- All transactions: dict[str, Transaction] (for audit trail and history queries)
- Time zone: UTC for all date/time operations

## Public API

### Account Management

#### open_account(owner, kind='checking')

**Signature**:
```python
def open_account(owner: str, kind: str = 'checking') -> str
```

**Parameters**:
- `owner`: Account holder's full name, must be non-empty string
- `kind`: Account type, must be either 'checking' or 'savings'

**Returns**:
- str: New account ID (UUID)

**Validation Rules**:
- owner cannot be empty or None
- owner cannot contain special characters (alphanumeric and spaces only)
- kind must be 'checking' or 'savings', case-insensitive

**Returns**:
- New account with initial balance 0, daily counters reset

**Failure Modes**:
- TypeError if owner is not a string or kind is not a string
- ValueError if owner is empty/whitespace
- ValueError if kind is not 'checking' or 'savings'

#### close_account(account_id)

**Signature**:
```python
def close_account(account_id: str) -> None
```

**Parameters**:
- `account_id`: ID of the account to close

**Validation Rules**:
- Account must exist
- Account must have status 'active'
- Account balance must be exactly 0
- Account must have no pending transactions

**Failure Modes**:
- KeyError if account_id doesn't exist
- ValueError if account is not active
- ValueError if account balance is not 0
- ValueError if account has daily withdrawals today

### Core Banking Operations

#### balance(account_id)

**Signature**:
```python
def balance(account_id: str) -> float
```

**Parameters**:
- `account_id`: ID of the account

**Returns**:
- float: Current account balance

**Validation Rules**:
- Account must exist
- Account must be active

**Returns**:
- Account balance as float

**Failure Modes**:
- KeyError if account_id doesn't exist

#### deposit(account_id, amount)

**Signature**:
```python
def deposit(account_id: str, amount: float) -> float
```

**Parameters**:
- `account_id`: ID of the account to deposit to
- `amount`: Amount to deposit, must be positive

**Validation Rules**:
- Account must exist and be active
- Amount must be positive (> 0)
- Amount must not exceed 100000 (reasonable daily limit)
- Cannot deposit if account is closed

**Returns**:
- float: New balance after deposit

**Transaction Details**:
- Creates deposit transaction
- Updates account balance
- Resets daily withdrawal counter if new day

**Failure Modes**:
- KeyError if account_id doesn't exist
- ValueError if account not active
- ValueError if amount is not positive
- ValueError if amount exceeds daily limit
- RuntimeError if account closed

#### withdraw(account_id, amount)

**Signature**:
```python
def withdraw(account_id: str, amount: float) -> float
```

**Parameters**:
- `account_id`: ID of the account
- `amount`: Amount to withdraw, must be positive

**Validation Rules**:
- Account must exist and be active
- Account must have sufficient balance
- Amount must be positive (> 0)
- For checking accounts: per-transaction maximum 2500, daily maximum 10000 (soft limit)
- For savings accounts: per-transaction maximum 500, daily maximum 2500 (hard limit per FCA rules)
- Account must have remaining daily withdrawal limit capacity

**Returns**:
- float: New balance after withdrawal

**Transaction Details**:
- Creates withdrawal transaction
- Increments daily withdrawal counter
- Increments daily withdrawn amount
- Resets daily counters if new UTC day

**Failure Modes**:
- KeyError if account_id doesn't exist
- ValueError if account not active
- ValueError if insufficient funds
- ValueError if amount is not positive
- ValueError if amount exceeds per-transaction limit
- ValueError if amount would exceed daily limit
- RuntimeError if account closed

#### transfer(from_id, to_id, amount, idempotency_key=None)

**Signature**:
```python
def transfer(from_id: str, to_id: str, amount: float, idempotency_key: str = None) -> str
```

**Parameters**:
- `from_id`: Source account ID
- `to_id`: Destination account ID
- `amount`: Amount to transfer, must be positive
- `idempotency_key`: Optional key to prevent duplicate transfers

**Validation Rules**:
- Both accounts must exist and be active
- `from_id` != `to_id`
- Amount must be positive (> 0)
- Source account must have sufficient balance
- All validation rules for `withdraw()` must pass (per-account limits)
- Target account must be able to receive (not a specific limit, but must be active)
- Transfers between accounts in different daily windows are atomic

**Returns**:
- str: Transfer transaction ID

**Transaction Details**:
- Creates withdrawal transaction on `from_id`
- Creates deposit transaction on `to_id`
- Both operations part of same atomic unit
- Creates transfer metadata linking both transactions

**Idempotency Handling**:
- If `idempotency_key` provided, check for existing transfer with same key
- If exists, return existing transfer_id without creating new transactions
- Ensure consistency: complete withdrawal, deposit, and metadata

**Failure Modes**:
- KeyError if either account_id doesn't exist
- ValueError if either account not active
- ValueError if from_id == to_id
- ValueError if insufficient funds
- ValueError if amount is not positive
- All withdrawal validation errors
- RuntimeError if account closed
- RuntimeError if transfer is duplicate (idempotency_key conflict)

#### set_daily_withdraw_limit(account_id, limit)

**Signature**:
```python
def set_daily_withdraw_limit(account_id: str, limit: float) -> float
```

**Parameters**:
- `account_id`: ID of the account
- `limit`: New daily withdrawal limit in currency units

**Validation Rules**:
- Account must exist
- Account must be active
- Limit must be positive (> 0)
- For checking: must be >= 5000 if previously 10000, can increase without bound
- For savings: must follow regulatory constraints (<= 2500 per day per FCA)

**Returns**:
- float: New daily withdrawal limit

**Business Rules**:
- Cannot reduce checking account limit below previous value (customer protection)
- Cannot set savings account limit above 2500 (FCA compliance)
- Cannot set negative or zero limit

**Failure Modes**:
- KeyError if account_id doesn't exist
- ValueError if account not active
- ValueError if limit is not positive
- ValueError if limit reduction violates business rules
- RuntimeError if account closed

#### accrue_interest(account_id, rate)

**Signature**:
```python
def accrue_interest(account_id: str, rate: float) -> float
```

**Parameters**:
- `account_id`: ID of the savings account
- `rate`: Interest rate (decimal, e.g., 0.01 = 1%)

**Validation Rules**:
- Account must exist
- Account must be active
- Account must be of type 'savings'
- Rate must be non-negative (>= 0)
- Rate must be reasonable (e.g., <= 1.0 for 100% annual rate)

**Returns**:
- float: New balance after interest accrual

**Business Rules**:
- Only applicable to savings accounts
- Interest calculated as rate * balance (simple interest, not compounded)
- Interest cannot cause overdraft
- Interest transaction marked with type 'interest'

**Failure Modes**:
- KeyError if account_id doesn't exist
- ValueError if account not active
- ValueError if account type is not 'savings'
- ValueError if rate is negative
- RuntimeError if account closed

#### history(account_id)

**Signature**:
```python
def history(account_id: str) -> list[dict]
```

**Parameters**:
- `account_id`: ID of the account

**Validation Rules**:
- Account must exist
- Account must be active

**Returns**:
- list[dict]: List of transaction records in chronological order
- Each record includes transaction details (id, type, amount, timestamp, balance_after)

**Ordering**:
- Chronological order (oldest first)
- Include all transaction types: deposit, withdraw, transfer_in, transfer_out, interest

**Failure Modes**:
- KeyError if account_id doesn't exist
- ValueError if account not active

### Statements

#### statement(account_id)

**Signature**:
```python
def statement(account_id: str) -> dict
```

**Parameters**:
- `account_id`: ID of the account

**Returns**:
```python
{
    'opening': {
        'balance': float,
        'date': datetime
    },
    'closing': {
        'balance': float,
        'date': datetime
    },
    'transactions': [
        {
            'id': str,
            'type': str,
            'amount': float,
            'timestamp': datetime,
            'balance_after': float,
            'description': str  # Optional readable description
        }
    ]
}
```

**Validation Rules**:
- Account must exist
- Account must be active

**Opening Balance**:
- First transaction in history (timestamp of account creation)

**Closing Balance**:
- Current balance at time of statement generation

**Failure Modes**:
- KeyError if account_id doesn't exist
- ValueError if account not active

### Reporting

#### total_assets()

**Signature**:
```python
def total_assets() -> float
```

**Returns**:
- float: Sum of all active account balances

**Business Rules**:
- Only includes accounts with status 'active'
- Excluding closed accounts
- High precision for financial reporting

## Validation Rules

### Amount Validation
- Must be of type float
- Must be positive (> 0)
- Must not exceed system limits (100000 daily deposit limit, etc.)
- Must satisfy decimal precision requirements (no floating-point rounding errors in business logic)

### Account Validation
- Account IDs must be unique UUIDs
- Owner names: non-empty strings, alphanumeric + spaces only, max 100 chars
- Account types: 'checking' or 'savings' (case-insensitive)
- Account status: 'active' or 'closed'

### Transaction Validation
- Transaction amounts must maintain balance invariants
- All transactions must have associated metadata
- Timestamps must be in UTC
- Transaction IDs must be unique

## Failure Modes and Error Handling

### Exception Types
- **KeyError**: Account not found
- **ValueError**: Invalid input parameters, business rule violations
- **RuntimeError**: System-level errors, invalid state, compliance issues

### Error Messages
- Must be human-readable and specific
- Include context (account_id, amount, etc.)
- Explain why operation failed and how to fix it

### Business Rule Violations
- Cannot withdraw more than available balance
- Cannot withdraw more than daily limits
- Cannot close account with non-zero balance
- Cannot reduce checking daily limit below previous value
- Cannot set savings daily limit above regulatory maximum

## Module Structure and Interactions

### Module Breakdown

#### account.py
- Account class definition
- Account validation logic
- Account state management

#### transaction.py
- Transaction class definition
- Transaction creation and validation
- Transaction history management

#### operations.py
- Core banking operations (deposit, withdraw, transfer, etc.)
- Business rule enforcement
- Transaction orchestration

#### interest.py
- Interest calculation logic
- Savings account specific operations
- Accrual scheduling

#### statements.py
- Statement generation
- Report formatting
- Historical data retrieval

#### audit.py
- Full transaction audit trail
- Immutable log of all operations
- Compliance reporting

#### __init__.py
- Top-level Bank class
- Public API facade
- Module composition and initialization

### Module Interactions

1. **Central Coordinator**: All modules interact through the Bank class
2. **Thread Safety**: All modules must be thread-safe for concurrent access
3. **Atomic Operations**: Transfers and multi-transaction operations must be atomic
4. **Data Integrity**: Strong consistency for all operations
5. **Error Propagation**: Errors propagate through module boundaries with context preservation

## Design Decisions and Best Practices

### Financial Integrity
- No floating-point arithmetic for money (use Decimal internally)
- Strong validation before any state changes
- Comprehensive audit trail of all operations
- Atomic transfers to prevent partial operations
- Business rule enforcement at all levels

### Performance Considerations
- Read operations optimized for fast retrieval
- Write operations cached where appropriate
- Efficient query support for reports
- Memory-efficient storage of transaction history

### Compliance
- Regulatory limits enforced (especially for savings accounts)
- Complete audit trail for all operations
- Daily limits tracking per account
- Immutable transaction records

### Testing and Reliability
- Comprehensive unit tests for all validation rules
- Integration tests for cross-module interactions
- Property-based testing for edge cases
- Fault tolerance testing for error conditions

## Implementation Requirements

1. **Strict API Compliance**: Exact function signatures as defined
2. **Production Readiness**: Error handling, validation, and audit trails
3. **Performance**: Efficient for moderate to high transaction volumes
4. **Maintainability**: Well-structured modules with clear separation of concerns
5. **Testability**: Comprehensive unit and integration test coverage
6. **Documentation**: Self-documenting code with clear error messages

## Non-Functional Requirements

- Thread-safe implementation
- Memory-efficient for long-running systems
- Zero tolerance for data corruption
- Complete audit trail of all operations
- Comprehensive error handling and reporting
- Support for high throughput during peak banking hours