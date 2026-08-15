# Bank Package Specification

## Overview

A robust, in-memory multi-account banking service that implements a complete financial system with correctness, validation, limits, interest, statements, and a complete audit trail.

## Architecture Overview

The banking service is organized into the following modules:

### Core Modules
- `bank/` - Top-level package with `Bank` class
- `bank/accounts.py` - Account management and lifecycle
- `bank/transactions.py` - Transaction processing and audit trail
- `bank/interest.py` - Interest calculation for savings accounts
- `bank/limits.py` - Daily withdrawal limit enforcement
- `bank/statements.py` - Statement generation and formatting

### Data Model

#### Account Types
- **Checking**: Basic accounts with no interest
- **Savings**: Accounts that earn interest on balance

#### Transaction
- Each transaction has a unique ID, timestamp, type, amount, and description
- Types: `DEPOSIT`, `WITHDRAW`, `TRANSFER_OUT`, `TRANSFER_IN`, `INTEREST`
- Maintained in chronological order for audit trail

#### Account Attributes
- `id`: Unique account identifier
- `owner`: Account owner's name
- `type`: 'checking' or 'savings'
- `balance`: Current account balance
- `daily_withdraw_limit`: Maximum amount that can be withdrawn in a day
- `daily_withdraw_used`: Amount withdrawn so far today
- `transactions`: List of transaction records
- `created_at`: Account creation timestamp

### Transaction Idempotency

The `transfer` method supports idempotency through the `idempotency_key` parameter:
- If provided, transfers with the same key are only executed once
- Subsequent transfers with the same key return the existing transfer result
- Uses a hash of the key for transaction identification

## Public Operations

### Bank.open_account(owner, kind='checking')
**Purpose**: Create a new account

**Parameters**:
- `owner`: str - Account owner's name
- `kind`: str - 'checking' or 'savings' (defaults to 'checking')

**Returns**: Account ID (int)

**Validation**:
- Owner must not be empty or None
- Kind must be 'checking' or 'savings'

**Throws**:
- ValueError: If validation fails

**Side Effects**:
- Creates new account in internal state
- Adds creation transaction to audit trail

### Bank.deposit(account_id, amount)
**Purpose**: Deposit funds into an account

**Parameters**:
- `account_id`: int - Account identifier
- `amount`: float - Amount to deposit (must be positive)

**Returns**: None

**Validation**:
- Account must exist
- Amount must be greater than 0

**Throws**:
- KeyError: If account doesn't exist
- ValueError: If amount is not positive

**Side Effects**:
- Increases account balance
- Creates deposit transaction

### Bank.withdraw(account_id, amount)
**Purpose**: Withdraw funds from an account

**Parameters**:
- `account_id`: int - Account identifier
- `amount`: float - Amount to withdraw (must be positive)

**Returns**: None

**Validation**:
- Account must exist
- Amount must be greater than 0
- Daily withdrawal limit must not be exceeded
- Account must have sufficient balance

**Throws**:
- KeyError: If account doesn't exist
- ValueError: If amount is not positive
- PermissionError: If daily limit would be exceeded
- InsufficientFundsError: If balance is insufficient

**Side Effects**:
- Decreases account balance
- Creates withdrawal transaction
- Updates daily withdrawal tracking

### Bank.balance(account_id)
**Purpose**: Get current account balance

**Parameters**:
- `account_id`: int - Account identifier

**Returns**: float - Current account balance

**Validation**:
- Account must exist

**Throws**:
- KeyError: If account doesn't exist

### Bank.transfer(from_id, to_id, amount, idempotency_key=None)
**Purpose**: Transfer funds between accounts

**Parameters**:
- `from_id`: int - Source account identifier
- `to_id`: int - Destination account identifier
- `amount`: float - Amount to transfer (must be positive)
- `idempotency_key`: str - Optional key for idempotency

**Returns**: None

**Validation**:
- Both accounts must exist
- Amount must be greater than 0
- Source account must have sufficient balance
- Daily withdrawal limit must not be exceeded

**Throws**:
- KeyError: If either account doesn't exist
- ValueError: If amount is not positive
- InsufficientFundsError: If source has insufficient balance
- PermissionError: If daily limit would be exceeded

**Side Effects**:
- Decreases source account balance
- Increases destination account balance
- Creates transfer transactions for both accounts
- Respects idempotency if key provided

### Bank.history(account_id)
**Purpose**: Get transaction history for an account

**Parameters**:
- `account_id`: int - Account identifier

**Returns**: list of dict - Transaction records in chronological order

**Validation**:
- Account must exist

**Throws**:
- KeyError: If account doesn't exist

**Transaction Record Format**:
```python
{
    'id': str - Transaction ID,
    'timestamp': datetime - Transaction timestamp,
    'type': str - 'DEPOSIT', 'WITHDRAW', 'TRANSFER_OUT', 'TRANSFER_IN', 'INTEREST',
    'amount': float - Transaction amount,
    'balance_after': float - Account balance after this transaction,
    'description': str - Human-readable description,
    'metadata': dict - Additional transaction data (e.g., transfer partner)
}
```

### Bank.set_daily_withdraw_limit(account_id, limit)
**Purpose**: Set daily withdrawal limit for an account

**Parameters**:
- `account_id`: int - Account identifier
- `limit`: float - Daily withdrawal limit (must be non-negative)

**Returns**: None

**Validation**:
- Account must exist
- Limit must be non-negative

**Throws**:
- KeyError: If account doesn't exist
- ValueError: If limit is negative

### Bank.accrue_interest(account_id, rate)
**Purpose**: Apply interest to a savings account

**Parameters**:
- `account_id`: int - Account identifier
- `rate`: float - Interest rate as decimal (e.g., 0.01 for 1%)

**Returns**: None

**Validation**:
- Account must exist
- Account must be of type 'savings'
- Rate must be between 0 and 1

**Throws**:
- KeyError: If account doesn't exist
- ValueError: If account is not savings or rate is invalid

**Side Effects**:
- Increases account balance by rate * balance
- Creates interest transaction

### Bank.statement(account_id)
**Purpose**: Generate a statement for an account

**Parameters**:
- `account_id`: int - Account identifier

**Returns**: dict - Statement with opening, closing, and transactions

**Statement Format**:
```python
{
    'opening': {
        'date': str - Account opening date in ISO format,
        'balance': float - Account balance on opening date
    },
    'closing': {
        'date': str - Statement generation date in ISO format,
        'balance': float - Current account balance
    },
    'transactions': list of transaction records (from history)
}
```

**Validation**:
- Account must exist

**Throws**:
- KeyError: If account doesn't exist

### Bank.total_assets()
**Purpose**: Get the sum of all account balances

**Parameters**: None

**Returns**: float - Sum of all account balances

### Bank.close_account(account_id)
**Purpose**: Close an account

**Parameters**:
- `account_id`: int - Account identifier

**Returns**: None

**Validation**:
- Account must exist
- Account must be of type 'checking'
- Balance must be exactly 0

**Throws**:
- KeyError: If account doesn't exist
- ValueError: If account is not a checking account
- BalanceError: If balance is not exactly 0

**Side Effects**:
- Removes account from internal state
- Creates close transaction

## Error Classes

The module defines the following custom exceptions:

### InsufficientFundsError(Exception)
Thrown when attempting to withdraw or transfer more money than available in an account.

### PermissionError(Exception)
Thrown when attempting to perform an operation that violates account limits (e.g., daily withdrawal limit).

### BalanceError(Exception)
Thrown when attempting to close an account with a non-zero balance.

## Implementation Notes

### Thread Safety
This implementation is not thread-safe. All operations should be performed on a single thread or external locking should be implemented when using across threads.

### Idempotency
Idempotency is managed at the transaction level. If a transfer with the same idempotency key is attempted multiple times, the first successful transfer is recorded and subsequent attempts with the same key return the existing result.

### Validation
All input validation should occur at the start of each operation before any state changes are made.

### Audit Trail
Every financial operation creates a transaction record that is immutably stored in the account's history.

## Module Interaction

1. **Bank** orchestrates operations and maintains global state
2. **Accounts** manages account lifecycle and basic properties
3. **Transactions** handles transaction creation and history management
4. **Interest** performs interest calculations for savings accounts
5. **Limits** enforces daily withdrawal constraints
6. **Statements** formats and generates account statements

Modules communicate through the Bank class which holds all account data and delegates to specific modules as needed.

## Testing Considerations

Key test scenarios include:
- Basic operations (deposit, withdraw, transfer)
- Edge cases (zero amounts, negative amounts, large amounts)
- Error conditions (insufficient funds, daily limits, invalid accounts)
- Interest calculations for savings accounts
- Statement generation with various transaction types
- Idempotency in transfers
- Account closing scenarios
- Data persistence and audit trail integrity