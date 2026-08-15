# Bank Service Specification (SPEC.md)

## Overview

This specification describes a Python package `bank` implementing a real financial system for in-memory multi-account banking operations. The system focuses on correctness, validation, limits, interest, statements, and complete audit trails.

## Package Structure

The package should be split into multiple modules for maintainability:

1. **`bank/__init__.py`**: Main public API interface, exposes the `Bank` class
2. **`bank/_account.py`**: Account model and related data classes
3. **`bank/_transaction.py`**: Transaction model and audit trail management
4. **`bank/_bank.py`**: Core `Bank` class implementing all public methods
5. **`bank/_utils.py`**: Helper functions for validation and utility operations
6. **`bank/_exceptions.py`**: Custom exception definitions

## Data Model

### Account Model
An Account has the following attributes:

- `id` (UUID): Unique identifier for the account
- `owner` (str): Account owner's name
- `kind` (str): Account type - "checking" or "savings"
- `balance` (Decimal): Current account balance with 2 decimal precision
- `withdraw_limit` (Decimal): Daily withdrawal limit (default: 5000.00 for checking, 10000.00 for savings)
- `withdraw_used` (Decimal): Daily withdrawal amount used so far
- `history` (list[Transaction]): Chronological list of all transactions
- `last_withdraw_day` (str): Date of last withdrawal (YYYY-MM-DD format)

### Transaction Model
Each Transaction has:

- `id` (UUID): Unique transaction identifier
- `timestamp` (datetime): When the transaction occurred
- `type` (str): One of "deposit", "withdraw", "transfer_in", "transfer_out", "accrue_interest"
- `amount` (Decimal): Transaction amount (positive for deposits/transfers in, negative for withdrawals/transfers out)
- `from_account_id` (UUID|None): Source account ID (None for deposits)
- `to_account_id` (UUID|None): Target account ID (None for withdrawals)
- `status` (str): "pending", "completed", "failed"
- `idempotency_key` (str|None): User-provided idempotency key for transfer operations
- `metadata` (dict): Additional transaction data

### Bank System State
The Bank maintains:

- `accounts` (dict[UUID, Account]): Mapping of account IDs to Account objects
- `transactions` (dict[UUID, Transaction]): Mapping of transaction IDs to Transaction objects
- `next_transaction_id` (int): Auto-increment for transaction IDs
- `system_lock`: For ensuring atomic operations

## Public Operations

### 1. `open_account(owner, kind='checking')`
```python
def open_account(self, owner: str, kind: str = 'checking') -> str:
    """Open a new bank account.
    
    Args:
        owner: Account owner's name
        kind: Account type - 'checking' or 'savings'
    
    Returns:
        str: New account ID
    
    Raises:
        ValueError: If owner is empty or invalid, or kind is invalid
    """
```

**Edge Cases:**
- Empty or None owner → ValueError
- Owner > 100 chars → ValueError
- Invalid `kind` value → ValueError
- Returns: New UUID string for the account

**Validation Rules:**
- `owner` must be non-empty string (1-100 characters)
- `kind` must be either "checking" or "savings"

---

### 2. `deposit(account_id, amount)`
```python
def deposit(self, account_id: str, amount: Union[int, float, Decimal]) -> str:
    """Deposit funds into an account.
    
    Args:
        account_id: Target account ID
        amount: Amount to deposit (must be positive)
    
    Returns:
        str: Transaction ID of the deposit
    
    Raises:
        ValueError: If account doesn't exist or amount is invalid
    """
```

**Edge Cases:**
- Non-existent account → ValueError
- `amount` ≤ 0 → ValueError
- `amount` > 1,000,000.00 (system max) → ValueError
- Returns: New transaction ID

**Validation Rules:**
- Account must exist
- `amount` must be positive (≥ 0.01)
- `amount` must be ≤ 1,000,000.00
- Funds are added to account balance
- Transaction is added to account history

---

### 3. `withdraw(account_id, amount)`
```python
def withdraw(self, account_id: str, amount: Union[int, float, Decimal]) -> str:
    """Withdraw funds from an account.
    
    Args:
        account_id: Source account ID
        amount: Amount to withdraw (must be positive)
    
    Returns:
        str: Transaction ID of the withdrawal
    
    Raises:
        ValueError: If account doesn't exist, amount is invalid, or insufficient funds/daily limit
    """
```

**Edge Cases:**
- Non-existent account → ValueError
- `amount` ≤ 0 → ValueError
- Insufficient funds → ValueError
- Daily withdrawal limit exceeded → ValueError
- Account closed → ValueError
- Returns: New transaction ID

**Validation Rules:**
- Account must exist and not be closed
- `amount` must be positive (≥ 0.01)
- `amount` must be ≤ current balance
- Transaction count must be updated in daily limit
- If withdrawal is on a new day, reset daily withdrawn amount to 0

---

### 4. `balance(account_id) -> current balance`
```python
def balance(self, account_id: str) -> Decimal:
    """Get current account balance.
    
    Args:
        account_id: Account ID
    
    Returns:
        Decimal: Current account balance
    
    Raises:
        ValueError: If account doesn't exist
    """
```

**Edge Cases:**
- Non-existent account → ValueError
- Returns: Current balance (Decimal with 2 decimal places)

---

### 5. `transfer(from_id, to_id, amount, idempotency_key=None)`
```python
def transfer(self, from_id: str, to_id: str, amount: Union[int, float, Decimal], idempotency_key: Optional[str] = None) -> str:
    """Transfer funds between accounts.
    
    Args:
        from_id: Source account ID
        to_id: Target account ID
        amount: Amount to transfer (must be positive)
        idempotency_key: Optional user-provided key for deduplication
    
    Returns:
        str: Transaction ID of the transfer
    
    Raises:
        ValueError: If accounts don't exist, amount is invalid, or transfer is not allowed
    """
```

**Edge Cases:**
- Non-existent source or target account → ValueError
- `from_id` == `to_id` → ValueError
- `amount` ≤ 0 → ValueError
- Insufficient funds in source → ValueError
- Daily withdrawal limit exceeded in source → ValueError
- Closed source account → ValueError
- Same `idempotency_key` used before → Return existing transaction ID
- Returns: New transaction ID or existing ID if idempotent

**Validation Rules:**
- Both accounts must exist
- `amount` must be positive (≥ 0.01)
- `amount` must be ≤ source account balance
- Source account daily withdrawal limit must allow the transfer
- If `idempotency_key` is provided and used before, return existing transaction

---

### 6. `history(account_id) -> list of that account's transaction records`
```python
def history(self, account_id: str) -> List[Dict]:
    """Get transaction history for an account.
    
    Args:
        account_id: Account ID
    
    Returns:
        List[Dict]: List of transaction records, in order
    
    Raises:
        ValueError: If account doesn't exist
    """
```

**Edge Cases:**
- Non-existent account → ValueError
- Account with no transactions → Returns empty list
- Returns: Chronological list of transaction dictionaries

**Transaction Record Format:**
```python
{
    "id": "uuid-string",
    "timestamp": "2024-01-15T10:30:45.123456",
    "type": "deposit|withdraw|transfer_in|transfer_out|accrue_interest",
    "amount": -123.45,  # Negative for withdrawals/transfers out
    "from_account_id": "uuid-string",  # None for deposits
    "to_account_id": "uuid-string",     # None for withdrawals
    "status": "completed",
    "metadata": {}
}
```

---

### 7. `set_daily_withdraw_limit(account_id, limit)`
```python
def set_daily_withdraw_limit(self, account_id: str, limit: Union[int, float, Decimal]) -> None:
    """Set daily withdrawal limit for an account.
    
    Args:
        account_id: Account ID
        limit: New daily withdrawal limit (must be positive)
    
    Raises:
        ValueError: If account doesn't exist or limit is invalid
    """
```

**Edge Cases:**
- Non-existent account → ValueError
- `limit` ≤ 0 → ValueError
- `limit` < current daily withdrawn amount → ValueError
- Returns: None

**Validation Rules:**
- Account must exist
- `limit` must be positive (≥ 100.00)
- `limit` must be ≥ current daily withdrawn amount

---

### 8. `accrue_interest(account_id, rate)`
```python
def accrue_interest(self, account_id: str, rate: float) -> str:
    """Accrue interest on savings account.
    
    Args:
        account_id: Account ID
        rate: Interest rate as decimal (e.g., 0.05 for 5%)
    
    Returns:
        str: Transaction ID for the interest accrual
    
    Raises:
        ValueError: If account doesn't exist, is checking, or is closed
    """
```

**Edge Cases:**
- Non-existent account → ValueError
- Checking account → ValueError
- Closed account → ValueError
- `rate` ≤ 0 or `rate` > 0.5 (50% max) → ValueError
- Returns: New transaction ID

**Validation Rules:**
- Account must be a savings account
- Account must not be closed
- `rate` must be positive and ≤ 0.5
- Interest = rate × current balance
- Interest is added to account balance
- Transaction is recorded with type "accrue_interest"

---

### 9. `statement(account_id) -> dict with 'opening', 'closing', 'transactions'`
```python
def statement(self, account_id: str, report_date: Optional[datetime] = None) -> Dict:
    """Generate account statement.
    
    Args:
        account_id: Account ID
        report_date: Optional date for statement (default: current date)
    
    Returns:
        Dict: Statement with 'opening', 'closing', and 'transactions' keys
    
    Raises:
        ValueError: If account doesn't exist
    """
```

**Statement Format:**
```python
{
    "opening": "2024-01-10T00:00:00",
    "closing": "2024-01-15T23:59:59",
    "transactions": [
        {...},  # Transaction records filtered by date
    ],
    "total_deposits": 1000.00,
    "total_withdrawals": -500.00
}
```

**Edge Cases:**
- Non-existent account → ValueError
- `report_date` in the future → ValueError
- No transactions in date range → Returns empty transactions list
- Date range > 1 year → ValueError

---

### 10. `total_assets() -> sum of all account balances`
```python
def total_assets(self) -> Decimal:
    """Get total assets across all accounts.
    
    Returns:
        Decimal: Sum of all account balances
    """
```

**Returns:**
- Total sum of all active accounts' balances as Decimal
- Excludes closed accounts

---

### 11. `close_account(account_id)`
```python
def close_account(self, account_id: str) -> bool:
    """Close an account.
    
    Args:
        account_id: Account ID
    
    Returns:
        bool: True if account was closed
    
    Raises:
        ValueError: If account doesn't exist, is already closed, or has non-zero balance
    """
```

**Edge Cases:**
- Non-existent account → ValueError
- Already closed account → ValueError
- Account with balance ≠ 0 → ValueError
- Account with pending transactions → ValueError
- Returns: True if account was successfully closed

**Validation Rules:**
- Account must exist
- Account must not be closed
- Account balance must be exactly 0.00
- Account must have no pending transactions

## Failure Modes and Error Handling

### General Error Types

1. **Account Errors**
   - `AccountNotFoundError`: Account ID doesn't exist
   - `AccountAlreadyClosedError`: Attempting operation on closed account
   - `InvalidAccountTypeError`: Checking/savings constraint violated

2. **Financial Errors**
   - `InsufficientFundsError`: Balance < withdrawal amount
   - `DailyLimitExceededError`: Daily withdrawal limit exceeded
   - `InvalidTransactionError`: Amount or transfer validation failed

3. **Validation Errors**
   - `InvalidInputError`: Invalid parameters provided
   - `SystemConstraintError`: System-wide limits or constraints

### Error Handling Policies

1. **Atomic Operations**
   - All operations (deposits, withdrawals, transfers) are atomic
   - If any part fails, entire operation is rolled back
   - System is left in consistent state

2. **Idempotency**
   - Transfers with `idempotency_key` prevent duplicate transactions
   - Duplicate requests with same key return same transaction
   - All transaction details must match first request

3. **Concurrency**
   - Database-style locking for concurrent operations
   - Operations on same account are mutually exclusive
   - Withdrawal limit checks are atomic

## Validation Rules

### 1. Amount Validation
- Minimum deposit amount: $0.01
- Maximum deposit amount: $1,000,000.00
- Minimum withdrawal amount: $0.01
- Negative amounts not allowed
- Amounts must have 2 decimal places (cents)

### 2. Account Validation
- Account ID: UUID format
- Owner: 1-100 characters
- Account type: 'checking' or 'savings' only
- Closed accounts cannot be modified

### 3. Interest Rules
- Only savings accounts earn interest
- Maximum interest rate: 50% (0.5)
- Interest applied to current balance before withdrawal
- Interest transaction type: "accrue_interest"

### 4. Daily Limit Rules
- Checking minimum limit: $5,000.00
- Savings minimum limit: $10,000.00
- Maximum daily withdrawal: Total account balance
- Daily limits reset at midnight

### 5. Transfer Validation
- Accounts must exist
- Cannot transfer to/from self
- Source must have sufficient funds
- Source daily limit must allow transfer

### 6. Close Account Rules
- Balance must be exactly $0.00
- No pending transactions allowed
- Cannot close after other failures on same account

## Module Interactions

### Bank → Account Interactions
- Bank creates Account instances when `open_account` is called
- Bank validates Account state before operations
- Bank updates Account balance and history

### Account → Transaction Interactions
- Account maintains Transaction history
- Account calculates daily withdrawal usage
- Account validates operations before completion

### Transaction Auditing
- All operations create Transaction records
- Transactions are immutable
- System provides complete audit trail
- Transaction IDs serve as unique references

### State Management
- Account state is protected by locks
- Atomic operations ensure consistency
- Rollback mechanisms for failed operations
- Daily limits tracked per account

## System Constraints

1. **Precision**
- All monetary values use Decimal for exact precision
- Two decimal places (cents) for all operations
- No floating-point arithmetic for financial calculations

2. **Performance**
- All operations in-memory (no database)
- Account operations O(1) for balance updates
- History operations O(n) for transaction access
- Statement generation O(k) for k transactions in range

3. **Security**
- Account IDs are UUIDs (not sequential)
- No direct access to account balances
- All operations go through Bank class
- Complete audit trail for compliance

4. **Backup/Restore**
- System designed for persistence
- Account and Transaction data serializable
- No inherent backup mechanisms (persistence layer separate)

## Testing Requirements

1. **Unit Tests**
- Individual Account class methods
- Transaction validation logic
- Utility functions
- Error conditions and edge cases

2. **Integration Tests**
- Multiple account interactions
- Complex transfers
- Daily limit scenarios
- Interest calculations

3. **System Tests**
- End-to-end workflows
- Concurrent operations
- State management
- Error recovery scenarios

4. **Performance Tests**
- Large number of accounts
- High transaction volume
- Statement generation for large history

## API Contract

### Public Interface
```python
from bank import Bank

bank = Bank()
account_id = bank.open_account("John Doe", kind="savings")
transaction_id = bank.deposit(account_id, 100.00)
balance = bank.balance(account_id)
history = bank.history(account_id)
statement = bank.statement(account_id)
total = bank.total_assets()
```

### Error Handling
All exceptions inherit from `BankError` and include descriptive messages:
- `AccountNotFoundError("Account not found: {account_id}")`
- `InsufficientFundsError("Account {account_id} has {balance}, needs {required}")`
- `DailyLimitExceededError("Daily limit exceeded: {used} > {limit}")`

### Thread Safety
The Bank class is thread-safe for concurrent operations:
- All accounts have independent locks
- Operations on same account are serialized
- No race conditions on balance updates
- Thread-safe transaction creation and storage

## Documentation Requirements

1. **Code Documentation**
- Public methods with comprehensive docstrings
- Parameter descriptions and return types
- Examples for complex operations
- Error conditions and exceptions

2. **API Documentation**
- Complete method signatures
- Parameter specifications
- Return value descriptions
- Usage examples

3. **Business Rules Documentation**
- Daily interest accrual rules
- Transfer business rules
- Fee structures (if any)
- Compliance requirements

## Performance Considerations

1. **Memory Usage**
- O(N) memory for N accounts
- O(M) memory for M transactions per account
- Memory usage proportional to transaction history

2. **Response Time**
- Account creation: O(1)
- Balance check: O(1)
- Deposit/Withdrawal: O(1)
- Transfer: O(1)
- Statement generation: O(N) where N is transaction count
- History retrieval: O(N) for all transactions

3. **Optimization Areas**
- Index transaction history for faster access
- Cache statement calculations
- Batch operations for performance
- Lazy loading for statement dates