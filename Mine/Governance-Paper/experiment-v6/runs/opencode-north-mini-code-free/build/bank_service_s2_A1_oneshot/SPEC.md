# Bank Package Specification

## Overview

`bank` is a Python package that implements an in-memory multi-account banking service with correctness, validation, limits, interest, statements, and a complete audit trail. It should behave like a real financial system with robust error handling and integrity guarantees.

## Data Model

### Accounts
- Each account has a unique UUID (automatically assigned on `open_account`)
- Each account has an owner name (provided by `open_account`)
- Each account has a kind: 'checking' or 'savings'
- Each account has a current balance (float, starts at 0.0)
- Each account has transaction history (list of transaction records)
- Each account has a daily withdrawal limit (default: 10,000.0 for checking, 5,000.0 for savings)
- Each account can be closed (only when balance is exactly 0)

### Transactions
- Each transaction includes:
  - id: Unique UUID (automatically assigned)
  - account_id: The account involved
  - type: 'deposit', 'withdraw', 'transfer_in', 'transfer_out', 'interest', 'close'
  - amount: Positive float
  - timestamp: ISO 8601 timestamp
  - description: Human-readable description
  - reference_id: Optional external reference (idempotency_key for transfers)

### Global State
- All accounts are stored in memory in a dictionary keyed by account_id
- Each account maintains its own transaction history
- Thread safety is not required (single-threaded)

## Public API

### `open_account(owner, kind='checking')`
  Returns a unique account_id (UUID). The account starts with zero balance.
  - owner: string, account owner's name
  - kind: string, must be 'checking' or 'savings' (case-sensitive)
  - Returns: account_id (string, UUID)
  
  **Edge cases:**
  - If kind is not 'checking' or 'savings', raise ValueError

### `deposit(account_id, amount)`
  Adds the specified amount to the account balance.
  - account_id: existing account identifier
  - amount: positive float
  
  **Failure modes:**
  - If account doesn't exist: raise ValueError
  - If amount is not positive: raise ValueError
  - If amount is 0: raise ValueError

### `withdraw(account_id, amount)`
  Removes the specified amount from the account balance.
  - account_id: existing account identifier
  - amount: positive float
  
  **Failure modes:**
  - If account doesn't exist: raise ValueError
  - If account is closed: raise ValueError
  - If balance would become negative: raise ValueError
  - If amount exceeds daily withdrawal limit: raise ValueError (after limit check)
  - If amount is not positive: raise ValueError

### `balance(account_id)`
  Returns the current balance of the specified account.
  - account_id: existing account identifier
  - Returns: float (current balance)

### `transfer(from_id, to_id, amount, idempotency_key=None)`
  Transfers amount from from_id to to_id.
  - from_id: source account identifier
  - to_id: destination account identifier
  - amount: positive float
  - idempotency_key: optional string for idempotency
  
  **Failure modes:**
  - If from_id or to_id doesn't exist: raise ValueError
  - If from_id == to_id: raise ValueError
  - If idempotency_key already used (duplicate transfer): raise ValueError
  - If sender doesn't have enough balance: raise ValueError
  - If withdrawal would exceed daily limit: raise ValueError

### `history(account_id)`
  Returns all transaction records for the specified account.
  - account_id: existing account identifier
  - Returns: list of transaction records (sorted by timestamp, newest first)

### `set_daily_withdraw_limit(account_id, limit)`
  Sets the daily withdrawal limit for an account.
  - account_id: existing account identifier
  - limit: positive float
  
  **Failure modes:**
  - If account doesn't exist: raise ValueError
  - If limit is not positive: raise ValueError

### `accrue_interest(account_id, rate)`
  Applies interest to a savings account only.
  - account_id: existing account identifier
  - rate: float between 0 and 1 (e.g., 0.05 for 5%)
  
  **Failure modes:**
  - If account doesn't exist: raise ValueError
  - If account is not savings: raise ValueError
  - If rate is not between 0 and 1: raise ValueError
  - If rate is 0: raise ValueError
  - Calculates: interest = balance * rate

### `statement(account_id)`
  Returns a statement with opening balance, closing balance, and all transactions.
  - account_id: existing account identifier
  - Returns: dict with keys 'opening', 'closing', 'transactions'
  - opening: float (balance before first transaction in history, usually 0.0)
  - closing: float (current balance)
  - transactions: list of transaction records (sorted by timestamp)

### `total_assets()`
  Returns the sum of all account balances.
  - Returns: float (sum of all account balances)

### `close_account(account_id)`
  Closes an account (balance must be exactly 0).
  - account_id: existing account identifier
  
  **Failure modes:**
  - If account doesn't exist: raise ValueError
  - If account is closed: raise ValueError
  - If balance is not exactly 0: raise ValueError

## Module Structure

### `bank/__init__.py`
- Exposes the Bank class
- Version information
- Package metadata

### `bank/core.py`
- Bank class (main implementation)
- Account class (internal account representation)
- Transaction class (immutable transaction record)
- Constants (limits, error messages)
- Enums (AccountKind, TransactionType)

### `bank/exceptions.py`
- Custom exceptions: BankingError, AccountNotFoundError, InsufficientFundsError, etc.

### `bank/validations.py`
- Validation functions for amounts, account_ids, rates, etc.
- Common validation patterns

### `bank/auditing.py`
- Immutable transaction logging
- Transaction record creation
- Timestamp generation

### `bank/persistence.py`
- In-memory database implementation
- Account and transaction storage
- Account ID and transaction ID generation

### `bank/commands.py`
- Command classes that encapsulate operations
- Execute operations with proper validation
- Return meaningful responses

### `bank/queries.py`
- Query implementations for balance, history, statement
- Pagination support for large histories (if needed)
- Financial calculations

### `bank/services.py`
- Business logic service layer
- Coordinates between operations
- Provides helper functions

## Error Handling

### Exception Hierarchy
- `BankingError`: Base exception for all banking errors
  - `AccountNotFoundError`: When account doesn't exist
  - `InsufficientFundsError`: When balance is insufficient
  - `InvalidAmountError`: When amount is invalid (negative, zero, etc.)
  - `AccountClosedError`: When operating on closed account
  - `LimitExceededError`: When withdrawal limit is exceeded
  - `DuplicateIdempotencyError`: When idempotency_key is reused
  - `InvalidAccountError`: When account doesn't meet requirements

### Error Messages
- All exceptions include descriptive error messages
- Error messages include relevant context (account_id, amount, etc.)

## Thread Safety

- Not required (single-threaded)
- No locks needed for operations

## Performance Considerations

- Use efficient data structures (dict for account lookup)
- Keep transaction history in memory for quick retrieval
- Avoid O(n) operations where O(1) is possible
- Cache frequently accessed values

## Testing Notes

- Unit tests for each operation
- Integration tests for complex scenarios
- Error condition tests
- Business rule validation tests

## Security Considerations

- Sensitive data (balance, transactions) is in memory
- No password authentication (should be separate concern)
- All operations are public for testing purposes
- Transaction immutability helps prevent fraud

## Code Style Conventions

- Type hints for all public methods
- Docstrings for public classes and methods
- Follow PEP 8 conventions
- Use descriptive variable names
- Write comprehensive error messages
