# Bank Package Specification

## Overview

The `bank` package provides an in-memory multi-account banking service in Python.
It supports checking and savings accounts with deposits, withdrawals, transfers,
interest accrual, daily withdrawal limits, account statements, idempotent
operations, and a complete audit trail. The top-level class is imported as
`from bank import Bank`.

---

## 1. Data Model

### 1.1 Account

| Field                 | Type            | Description                                         |
|-----------------------|-----------------|-----------------------------------------------------|
| `account_id`          | `str`           | UUID v4 hex string, immutable                       |
| `owner`               | `str`           | Account holder name                                 |
| `kind`                | `str`           | `'checking'` or `'savings'`                         |
| `balance`             | `Decimal`       | Current balance (never negative)                    |
| `created_at`          | `datetime`      | Account creation timestamp (UTC)                    |
| `closed`              | `bool`          | Whether the account is closed                       |
| `daily_withdraw_limit`| `Decimal or None`| Per-day withdrawal cap (`None` = unlimited)        |
| `daily_withdrawn_today`| `Decimal`       | Amount withdrawn today (resets daily)               |
| `daily_withdraw_date` | `str or None`   | ISO date string (`YYYY-MM-DD`) of last withdrawal   |

### 1.2 Transaction

| Field              | Type            | Description                                    |
|--------------------|-----------------|------------------------------------------------|
| `transaction_id`   | `str`           | UUID v4 hex string, immutable                  |
| `account_id`       | `str`           | The account this transaction belongs to        |
| `type`             | `str`           | One of the transaction types below             |
| `amount`           | `Decimal`       | Positive amount (debit or credit indicated by type, not sign) |
| `balance_before`   | `Decimal`       | Account balance immediately before this txn    |
| `balance_after`    | `Decimal`       | Account balance immediately after this txn     |
| `timestamp`        | `datetime`      | Transaction timestamp (UTC)                    |
| `description`      | `str`           | Human-readable description                     |
| `idempotency_key`  | `str or None`   | Idempotency key (populated for transfers)      |

### 1.3 Transaction Types

| Type               | Meaning                                      |
|--------------------|----------------------------------------------|
| `account_opened`   | Account was created                          |
| `account_closed`   | Account was closed                           |
| `deposit`          | Funds deposited into account                 |
| `withdrawal`       | Funds withdrawn from account                 |
| `transfer_in`      | Funds received via internal transfer         |
| `transfer_out`     | Funds sent via internal transfer             |
| `interest`         | Interest credited to savings account         |

---

## 2. Module Architecture

```
bank/
  __init__.py       Re-exports Bank from .service
  exceptions.py     Exception class hierarchy (all inherit BankError)
  models.py         Account and Transaction dataclasses
  service.py        Bank class – all public API methods + internal helpers
```

### 2.1 Module Responsibilities

- **`__init__.py`** – Package entry point; makes `Bank` available as `from bank import Bank`.
- **`exceptions.py`** – Defines `BankError` (base) and one exception class per failure mode.
- **`models.py`** – Defines `Account` and `Transaction` as `@dataclass` with sensible defaults and auto-generated UUIDs.
- **`service.py`** – Implements the `Bank` class with every public method and internal helpers for validation, rounding, daily-limit tracking, idempotency, and audit-logging.

---

## 3. Public API Reference

### 3.1 `open_account(owner, kind='checking') -> str`

Opens a new account.

| Parameter | Type   | Default    | Description                |
|-----------|--------|------------|----------------------------|
| `owner`   | `str`  | —          | Account holder name        |
| `kind`    | `str`  | `checking` | `'checking'` or `'savings'`|

**Returns:** Account ID (UUID v4 string).

**Failure modes:**

| Condition                     | Exception              |
|-------------------------------|------------------------|
| `owner` is empty / blank      | `InvalidAmountError`   |
| `kind` not `'checking'`/`'savings'` | `InvalidAccountKindError` |

**Audit:** Writes an `account_opened` transaction (amount=0).

### 3.2 `deposit(account_id, amount) -> Transaction`

Deposits funds into an account.

| Parameter    | Type         | Description           |
|--------------|-------------|-----------------------|
| `account_id` | `str`       | Target account ID     |
| `amount`     | `int/float/str/Decimal` | Amount to deposit |

**Returns:** The `Transaction` record.

**Behavior:**
- Amounts are *rounded to 2 decimal places* (banker's rounding, ROUND_HALF_EVEN).
- Amount must be positive.

**Failure modes:**

| Condition                     | Exception                |
|-------------------------------|--------------------------|
| Account does not exist        | `AccountNotFoundError`   |
| Account is closed             | `AccountClosedError`     |
| Amount ≤ 0                    | `InvalidAmountError`     |

### 3.3 `withdraw(account_id, amount) -> Transaction`

Withdraws funds from an account.

| Parameter    | Type         | Description            |
|--------------|-------------|------------------------|
| `account_id` | `str`       | Target account ID      |
| `amount`     | `int/float/str/Decimal` | Amount to withdraw |

**Returns:** The `Transaction` record.

**Behavior:**
- Amount rounded to 2 decimal places.
- Amount must be positive.
- Balance must be ≥ amount.
- Daily withdrawal limit is checked and updated.

**Failure modes:**

| Condition                          | Exception                      |
|------------------------------------|--------------------------------|
| Account does not exist             | `AccountNotFoundError`         |
| Account is closed                  | `AccountClosedError`           |
| Amount ≤ 0                         | `InvalidAmountError`           |
| Amount > balance                   | `InsufficientFundsError`       |
| Amount > remaining daily limit     | `DailyWithdrawLimitExceededError` |

### 3.4 `balance(account_id) -> Decimal`

Returns the current balance. Works on open and closed accounts.

| Parameter    | Type   | Description         |
|--------------|--------|---------------------|
| `account_id` | `str`  | Target account ID   |

**Failure modes:**

| Condition                     | Exception              |
|-------------------------------|------------------------|
| Account does not exist        | `AccountNotFoundError` |

### 3.5 `transfer(from_id, to_id, amount, idempotency_key=None) -> dict`

Transfers funds between two accounts.

| Parameter          | Type         | Default | Description                      |
|--------------------|-------------|---------|----------------------------------|
| `from_id`          | `str`       | —       | Source account ID                |
| `to_id`            | `str`       | —       | Destination account ID           |
| `amount`           | `int/float/str/Decimal` | — | Amount to transfer          |
| `idempotency_key`  | `str or None` | `None` | Key for idempotent retries       |

**Returns:** `{'withdrawal': Transaction, 'deposit': Transaction}`

**Behavior:**
- Atomically debits `from_id` and credits `to_id`.
- Daily withdrawal limit is checked on the source account.
- If `idempotency_key` was previously used for a *successful* transfer, returns the cached result without re-executing.

**Failure modes:**

| Condition                          | Exception                      |
|------------------------------------|--------------------------------|
| Either account does not exist      | `AccountNotFoundError`         |
| Either account is closed           | `AccountClosedError`           |
| `from_id == to_id`                 | `SameAccountTransferError`     |
| Amount ≤ 0                         | `InvalidAmountError`           |
| Source balance insufficient        | `InsufficientFundsError`       |
| Source daily limit exceeded        | `DailyWithdrawLimitExceededError` |

### 3.6 `history(account_id) -> list[Transaction]`

Returns all transactions for an account in insertion (chronological) order.

| Parameter    | Type   | Description         |
|--------------|--------|---------------------|
| `account_id` | `str`  | Target account ID   |

Works on open and closed accounts.

**Failure modes:**

| Condition                     | Exception              |
|-------------------------------|------------------------|
| Account does not exist        | `AccountNotFoundError` |

### 3.7 `set_daily_withdraw_limit(account_id, limit) -> None`

Sets the daily withdrawal cap. Resets daily tracking state.

| Parameter    | Type                    | Description                         |
|--------------|-------------------------|-------------------------------------|
| `account_id` | `str`                   | Target account ID                   |
| `limit`      | `int/float/str/Decimal or None` | New limit (`None` = unlimited) |

If `limit` is `0`, no withdrawals are permitted. If `None`, no cap.

**Failure modes:**

| Condition                     | Exception              |
|-------------------------------|------------------------|
| Account does not exist        | `AccountNotFoundError` |
| `limit < 0`                   | `InvalidAmountError`   |

### 3.8 `accrue_interest(account_id, rate) -> None`

Accrues interest on a savings account.

| Parameter    | Type                      | Description                              |
|--------------|---------------------------|------------------------------------------|
| `account_id` | `str`                     | Target account ID                        |
| `rate`       | `int/float/str/Decimal`   | Interest rate as decimal (e.g., `0.05` = 5%) |

**Operation:** Adds `rate × balance` to the balance. Interest is rounded to 2 decimal places.

**Failure modes:**

| Condition                     | Exception              |
|-------------------------------|------------------------|
| Account does not exist        | `AccountNotFoundError` |
| Account is closed             | `AccountClosedError`   |
| Account kind is not `savings` | `SavingsOnlyError`     |
| `rate < 0`                    | `InvalidAmountError`   |

### 3.9 `statement(account_id) -> dict`

Generates an account statement covering the full account lifetime.

| Parameter    | Type   | Description         |
|--------------|--------|---------------------|
| `account_id` | `str`  | Target account ID   |

**Returns:**

```python
{
    'opening': Decimal('0'),         # initial balance at account creation
    'closing': Decimal('150.00'),    # current balance
    'transactions': [Transaction, ...],  # all transactions in order
}
```

**Failure modes:**

| Condition                     | Exception              |
|-------------------------------|------------------------|
| Account does not exist        | `AccountNotFoundError` |

### 3.10 `total_assets() -> Decimal`

Sum of balances across all **non-closed** accounts.

### 3.11 `close_account(account_id) -> None`

Closes an account. Only succeeds when balance is exactly 0.

| Parameter    | Type   | Description         |
|--------------|--------|---------------------|
| `account_id` | `str`  | Target account ID   |

**Audit:** Writes an `account_closed` transaction.

**Failure modes:**

| Condition                     | Exception                |
|-------------------------------|--------------------------|
| Account does not exist        | `AccountNotFoundError`   |
| Account already closed        | `AccountClosedError`     |
| Balance ≠ 0                   | `BalanceNotZeroError`    |

---

## 4. Error Handling

All exceptions inherit from `BankError(Exception)`.

| Exception                      | Raised When                                      |
|--------------------------------|--------------------------------------------------|
| `BankError`                    | Base; catch-all for any bank error               |
| `AccountNotFoundError`         | Referenced account does not exist                |
| `AccountClosedError`           | Mutation attempted on closed account             |
| `InvalidAmountError`           | Amount ≤ 0, non-finite, unparseable, or invalid  |
| `InsufficientFundsError`       | Balance < requested withdrawal/transfer amount   |
| `DailyWithdrawLimitExceededError` | Withdrawal exceeds remaining daily limit      |
| `InvalidAccountKindError`      | `kind` is not `'checking'` or `'savings'`       |
| `SavingsOnlyError`             | Operation only valid for savings accounts        |
| `SameAccountTransferError`     | Transfer source equals destination               |
| `BalanceNotZeroError`          | `close_account` called with non-zero balance     |

---

## 5. Edge Cases & Failure Modes

| Scenario                                     | Handling                                    |
|----------------------------------------------|---------------------------------------------|
| Empty/whitespace owner name                  | Raises `InvalidAmountError`                 |
| Unknown account kind                         | Raises `InvalidAccountKindError`            |
| Operation on non-existent account            | Raises `AccountNotFoundError`               |
| Deposit/withdraw/transfer on closed account  | Raises `AccountClosedError`                 |
| Zero or negative amount                      | Raises `InvalidAmountError`                 |
| Withdrawal exceeding balance                 | Raises `InsufficientFundsError`             |
| Withdrawal/transfer exceeding daily limit    | Raises `DailyWithdrawLimitExceededError`    |
| Daily limit resets on calendar day change    | Compares today's ISO date; resets if changed|
| Transfer between same account                | Raises `SameAccountTransferError`           |
| Interest on checking account                 | Raises `SavingsOnlyError`                   |
| Negative interest rate                       | Raises `InvalidAmountError`                 |
| Close with non-zero balance                  | Raises `BalanceNotZeroError`                |
| Close already-closed account                 | Raises `AccountClosedError`                 |
| Repeated idempotency key (same params)        | Returns cached result; no side effects      |
| NaN / Infinity amount                        | Raises `InvalidAmountError`                 |
| Amount with >2 decimal places                | Silently rounded to 2 places (ROUND_HALF_EVEN) |

---

## 6. Module Interaction Diagram

```
User code
    │
    ▼
bank.__init__
    │
    ├──► bank.service.Bank           ← public API, orchestrates all operations
    │       │
    │       ├──► bank.models.Account     ── data model
    │       ├──► bank.models.Transaction ── data model
    │       └──► bank.exceptions.*       ── error types
    │
    └──► (re-exports Bank to user)
```

- `Bank` never leaks internal state; callers interact exclusively through method calls.
- Transactions are append-only; history is immutable once recorded.
- Idempotency store prevents duplicate side-effects on retry.
