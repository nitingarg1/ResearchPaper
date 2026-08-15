# Bank Package

A complete in-memory banking service implementing account management, transactions, limits, interest, and audit trails.

## Overview

This module provides a real financial system simulation with:
- Account management with checking/savings types
- Comprehensive transaction recording and audit trails
- Daily withdrawal limits and validation
- Interest calculation for savings accounts
- Complete balance tracking and statements

## API Reference

Use `from bank import Bank` to access the main banking service.

### Account Management

- `open_account(owner, kind='checking')` - Create a new account
- `balance(account_id)` - Get current balance
- `close_account(account_id)` - Close account (balance must be 0)

### Transaction Operations

- `deposit(account_id, amount)` - Deposit funds
- `withdraw(account_id, amount)` - Withdraw funds with limit validation
- `transfer(from_id, to_id, amount, idempotency_key=None)` - Transfer funds
- `history(account_id)` - Get transaction history
- `statement(account_id)` - Get account statement

### Limits & Interest

- `set_daily_withdraw_limit(account_id, limit)` - Set withdrawal limit
- `accrue_interest(account_id, rate)` - Add interest to savings account

### System

- `total_assets()` - Sum of all account balances

## Examples

```python
from bank import Bank

bank = Bank()
account_id = bank.open_account("Alice", "savings")
bank.deposit(account_id, 1000)
bank.withdraw(account_id, 200)
bank.accrue_interest(account_id, 0.05)
print(bank.balance(account_id))
print(bank.total_assets())
```

## Structure

- `bank/__init__.py` - Package entry point
- `bank/bank.py` - Main Bank class with all operations
- `bank/accounts.py` - Account data model
- `bank/transactions.py` - Transaction handling and recording
- `bank/limits.py` - Daily withdrawal limit enforcement
- `bank/interest.py` - Interest calculation logic

## Testing

Create a test file to verify all functionality:

```python
test_bank.py
    basic_operations.py
    limits_validation.py
    interest_calculation.py
    transfer_operations.py
    audit_trail.py
```
