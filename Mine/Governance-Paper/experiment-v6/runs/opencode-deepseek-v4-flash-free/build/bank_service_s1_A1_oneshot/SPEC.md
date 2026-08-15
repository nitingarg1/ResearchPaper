# Bank — In-Memory Multi-Account Banking Service

## Overview

A Python package that implements an in-memory multi-account banking service with
full correctness guarantees: validation, limits, interest, statements, and a
complete audit trail. Exposes a single top-level class via `from bank import
Bank`.

---

## Data Model

### Account (`bank/account.py`)

| Field                | Type                  | Default       | Description                             |
|----------------------|------------------------|---------------|-----------------------------------------|
| `account_id`         | `int`                  | (required)    | Unique auto-incrementing ID             |
| `owner`              | `str`                  | (required)    | Account holder name (non-empty)          |
| `kind`               | `AccountKind`          | (required)    | `CHECKING` or `SAVINGS`                 |
| `status`             | `AccountStatus`        | `ACTIVE`      | `ACTIVE` or `CLOSED`                    |
| `balance`            | `Decimal`              | `"0"`         | Current balance (exact precision)        |
| `daily_withdraw_limit` | `Decimal or None`    | `None`        | Max total withdrawals per calendar day  |
| `opened_at`          | `datetime`             | `utcnow()`    | Account creation timestamp              |
| `closed_at`          | `datetime or None`     | `None`        | Timestamp when account was closed       |

### Transaction (`bank/transaction.py`)

| Field              | Type                  | Description                              |
|--------------------|------------------------|------------------------------------------|
| `txn_id`           | `int`                  | Unique auto-incrementing ID              |
| `account_id`       | `int`                  | Owning account ID                        |
| `type`             | `TransactionType`      | One of: `DEPOSIT`, `WITHDRAWAL`, `TRANSFER_IN`, `TRANSFER_OUT`, `INTEREST` |
| `amount`           | `Decimal`              | Signed amount (positive = credit, negative = debit) |
| `timestamp`        | `datetime`             | UTC timestamp of the operation           |
| `balance_before`   | `Decimal`              | Account balance before the transaction   |
| `balance_after`    | `Decimal`              | Account balance after the transaction    |
| `description`      | `str`                  | Human-readable description               |
| `idempotency_key`  | `str or None`          | Idempotency key (used for transfers)     |
| `transfer_pair_id` | `int or None`          | ID of the paired transaction (transfers) |

### Enums

- **`AccountKind`**: `CHECKING`, `SAVINGS`
- **`AccountStatus`**: `ACTIVE`, `CLOSED`
- **`TransactionType`**: `DEPOSIT`, `WITHDRAWAL`, `TRANSFER_IN`, `TRANSFER_OUT`, `INTEREST`

---

## Module Structure

```
bank/
  __init__.py     # Re-exports Bank from core
  account.py      # Account dataclass, AccountKind, AccountStatus enums
  transaction.py  # Transaction dataclass, TransactionType enum
  exceptions.py   # Custom exception hierarchy
  core.py         # Bank class (all public operations)
```

---

## Public API — Bank class

### `open_account(owner: str, kind: str = "checking") -> int`

Create a new account.

- **owner**: Must be a non-empty string. Leading/trailing whitespace is stripped.
- **kind**: `"checking"` or `"savings"`. Case-sensitive.
- **Returns**: Auto-incrementing integer account ID.
- **Raises**: `ValueError` if owner is empty or kind is invalid.

### `deposit(account_id: int, amount) -> Transaction`

Deposit funds into an active account.

- **amount**: Must be a positive number (`int`, `float`, or `Decimal`).
- **Returns**: The `Transaction` record.
- **Raises**: `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`.

### `withdraw(account_id: int, amount) -> Transaction`

Withdraw funds from an active account.

- **amount**: Must be positive. Account must have sufficient balance.
- Daily withdrawal limit is checked and updated.
- **Returns**: The `Transaction` record.
- **Raises**: `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`, `InsufficientFundsError`, `DailyWithdrawLimitExceededError`.

### `balance(account_id: int) -> Decimal`

Return the current balance of any account (including closed).

- **Raises**: `AccountNotFoundError`.

### `transfer(from_id: int, to_id: int, amount, idempotency_key: str | None = None) -> Transaction | None`

Transfer funds between two active accounts.

- Both accounts must exist and be active. Cannot transfer to self.
- Source account daily withdrawal limit is checked.
- **idempotency_key**: If provided and previously used, the transfer is a no-op
  and `None` is returned (safe for retry).
- **Returns**: The source account's `Transaction` record, or `None` if
  idempotency key was reused.
- **Raises**: `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`,
  `InsufficientFundsError`, `DailyWithdrawLimitExceededError`, `ValueError`.

### `history(account_id: int) -> list[Transaction]`

Return all transactions for an account, in chronological order.

- Works for closed accounts as well.
- **Raises**: `AccountNotFoundError`.

### `set_daily_withdraw_limit(account_id: int, limit) -> None`

Set the maximum total withdrawal amount per calendar day.

- **limit**: A non-negative number, or `None` to remove the limit.
- Tracking resets at midnight UTC (calendar day boundary).
- **Raises**: `AccountNotFoundError`, `ValueError`.

### `accrue_interest(account_id: int, rate) -> None`

Accrue interest on a savings account.

- **rate**: Non-negative decimal (e.g. `0.05` for 5%).
- Interest = `balance * rate`, rounded to nearest cent.
- Only works on savings accounts.
- **Raises**: `AccountNotFoundError`, `AccountClosedError`, `InvalidAccountKindError`, `ValueError`.

### `statement(account_id: int) -> dict`

Return a statement dict:
```python
{"opening": Decimal("0"),           # 0 (initial balance at account opening)
 "closing": <current_balance>,
 "transactions": [<Transaction>, ...]}
```

- **Raises**: `AccountNotFoundError`.

### `total_assets() -> Decimal`

Sum of all active (non-closed) account balances.

### `close_account(account_id: int) -> None`

Close an account. Allowed only when balance is exactly `0`.

- Sets status to `CLOSED` and records `closed_at` timestamp.
- **Raises**: `AccountNotFoundError`, `AccountClosedError`, `BankError`.

---

## Exception Hierarchy (`bank/exceptions.py`)

```
BankError (base)
├── AccountNotFoundError
├── AccountClosedError
├── InsufficientFundsError
├── InvalidAmountError
├── DailyWithdrawLimitExceededError
└── InvalidAccountKindError
```

---

## Edge Cases & Failure Modes

| Scenario | Behavior |
|----------|----------|
| Negative/zero amount | `InvalidAmountError` |
| Non-existent account ID | `AccountNotFoundError` |
| Operation on closed account | `AccountClosedError` |
| Overdraft attempt | `InsufficientFundsError` |
| Daily limit exceeded | `DailyWithdrawLimitExceededError` |
| Interest on checking account | `InvalidAccountKindError` |
| Close non-zero-balance account | `BankError` "balance must be 0" |
| Empty owner name | `ValueError` |
| Transfer to same account | `ValueError` "same account" |
| Invalid kind string | `ValueError` "Invalid account kind" |
| Duplicate idempotency key | No-op; returns `None` |
| Idempotency key on retry after partial failure | Not possible (key stored before execution) |
| `transfer()` fails after idempotency key stored | Key is burned; operation unsafe but documented |
| `accrue_interest()` with zero balance | No-op (interest_amount == 0) |
| Float precision | Converted via `Decimal(str(value))` |
| Daily limit tracking per calendar day | Resets at 00:00 UTC |
| Closed accounts in `total_assets()` | Excluded (but balance == 0 anyway) |
| `history()` on closed account | Returns full history |
| `balance()` on closed account | Returns final balance (0) |

---

## Internal State

The `Bank` class maintains:

- `_accounts: dict[int, Account]` — all accounts by ID
- `_transactions: dict[int, list[Transaction]]` — per-account transaction logs
- `_next_account_id: Iterator[int]` — auto-incrementing account ID generator
- `_next_txn_id: Iterator[int]` — auto-incrementing transaction ID generator
- `_idempotency_keys: set[str]` — used idempotency keys for transfers
- `_daily_withdrawals: dict[int, dict[date, Decimal]]` — per-account, per-date withdrawal totals

All amounts are stored as `Decimal` for exact arithmetic.
All timestamps use `datetime.utcnow()` (naive UTC).

---

## Thread Safety

This implementation is **not** thread-safe. A production system would require
locks or a transactional database.
