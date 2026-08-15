# Bank Package Specification

## Overview

`bank` is an in-memory multi-account banking service implemented as a Python
package.  It provides the full lifecycle of financial accounts — opening,
depositing, withdrawing, transferring, accruing interest, statements, closing —
with a complete audit trail and defence-in-depth validation.

The only public entry point is `from bank import Bank`.  Everything else is
internal.

---

## 1. Data Model

### 1.1 Account (internal, `_models.py`)

| Field                   | Type            | Description                                          |
|-------------------------|-----------------|------------------------------------------------------|
| `account_id`            | `int`           | Immutable, auto-incrementing identifier              |
| `owner`                 | `str`           | Non-empty, trimmed                                    |
| `kind`                  | `str`           | `'checking'` or `'savings'`                          |
| `balance`               | `float`         | Current balance; starts at 0.0                       |
| `daily_withdraw_limit`  | `float \| None` | Per-day withdrawal ceiling; `None` means unlimited   |
| `daily_withdrawn_today` | `float`         | Amount withdrawn today (resets on date change)        |
| `daily_limit_date`      | `str`           | ISO date (YYYY-MM-DD) of last daily-limit reset      |
| `is_open`               | `bool`          | `True` while account is active                        |
| `created_at`            | `datetime`      | Timestamp of account creation                        |

### 1.2 Transaction (internal, `_models.py`)

| Field              | Type            | Description                                       |
|--------------------|-----------------|---------------------------------------------------|
| `transaction_id`   | `int`           | Immutable, auto-incrementing identifier           |
| `account_id`       | `int`           | Account this transaction belongs to               |
| `type`             | `str`           | One of: `deposit`, `withdraw`, `transfer_out`, `transfer_in`, `interest`, `close` |
| `amount`           | `float`         | Signed in the direction of the account; always ≥ 0 |
| `before_balance`   | `float`         | Account balance immediately before this transaction |
| `after_balance`    | `float`         | Account balance immediately after this transaction  |
| `timestamp`        | `datetime`      | When the transaction was recorded                  |
| `description`      | `str`           | Human-readable summary of the event               |
| `idempotency_key`  | `str \| None`   | If set, links paired transfer transactions         |

---

## 2. Public API

### 2.1 `Bank.open_account(owner: str, kind: str = 'checking') -> int`

Creates a new account and returns its numeric ID.

| Failure mode                | Condition                                    | Exception            |
|-----------------------------|----------------------------------------------|----------------------|
| Empty owner                 | `owner` is `""`, whitespace-only, or `None`  | `ValueError`         |
| Invalid kind                | `kind` is not `'checking'` or `'savings'`    | `InvalidKindError`   |

### 2.2 `Bank.deposit(account_id: int, amount: float) -> Transaction`

Deposits funds into an open account.  Returns the recorded `Transaction`.

| Failure mode          | Condition                         | Exception              |
|-----------------------|-----------------------------------|------------------------|
| Non-positive amount   | `amount <= 0`                    | `InvalidAmountError`   |
| Account not found     | `account_id` does not exist       | `AccountNotFoundError` |
| Account closed        | Account is closed                 | `AccountClosedError`   |

### 2.3 `Bank.withdraw(account_id: int, amount: float) -> Transaction`

Withdraws funds from an open account.  Returns the recorded `Transaction`.

| Failure mode               | Condition                        | Exception                     |
|----------------------------|----------------------------------|-------------------------------|
| Non-positive amount        | `amount <= 0`                    | `InvalidAmountError`          |
| Account not found          | `account_id` does not exist      | `AccountNotFoundError`        |
| Account closed             | Account is closed                | `AccountClosedError`          |
| Insufficient funds         | `balance < amount`               | `InsufficientFundsError`      |
| Exceeds daily limit        | Withdraw pushes past daily cap   | `DailyWithdrawLimitExceededError` |

### 2.4 `Bank.balance(account_id: int) -> float`

Returns the current balance.  Works on both open and closed accounts.

| Failure mode          | Condition                     | Exception              |
|-----------------------|-------------------------------|------------------------|
| Account not found     | `account_id` does not exist   | `AccountNotFoundError` |

### 2.5 `Bank.transfer(from_id: int, to_id: int, amount: float, idempotency_key: str | None = None) -> dict`

Transfers funds from one open account to another.  Returns a dict:

```python
{'from_transaction': Transaction, 'to_transaction': Transaction}
```

**Idempotency**: when `idempotency_key` is provided and a prior transfer with
the same key exists *with identical parameters*, the original result is
returned without re-execution.  If the same key exists but with *different*
parameters, `IdempotencyKeyConflictError` is raised.

| Failure mode                     | Condition                                      | Exception                      |
|----------------------------------|------------------------------------------------|--------------------------------|
| Non-positive amount              | `amount <= 0`                                  | `InvalidAmountError`           |
| Same-account transfer            | `from_id == to_id`                             | `SameAccountTransferError`     |
| Source not found                 | `from_id` does not exist                       | `AccountNotFoundError`         |
| Destination not found            | `to_id` does not exist                         | `AccountNotFoundError`         |
| Source closed                    | Source is closed                               | `AccountClosedError`           |
| Destination closed               | Destination is closed                          | `AccountClosedError`           |
| Insufficient funds (source)      | `source.balance < amount`                      | `InsufficientFundsError`       |
| Exceeds daily limit (source)     | Transfer pushes source past daily cap          | `DailyWithdrawLimitExceededError` |
| Idempotency-key conflict         | Same key, different parameters                 | `IdempotencyKeyConflictError`  |

### 2.6 `Bank.history(account_id: int) -> list[Transaction]`

Returns all transactions for the given account in chronological order.
Works on closed accounts.

| Failure mode          | Condition                     | Exception              |
|-----------------------|-------------------------------|------------------------|
| Account not found     | `account_id` does not exist   | `AccountNotFoundError` |

### 2.7 `Bank.set_daily_withdraw_limit(account_id: int, limit: float | None) -> None`

Sets or removes the daily withdrawal ceiling for an account.  Resets that
account's today-withdrawn counter.

| Failure mode          | Condition                        | Exception              |
|-----------------------|----------------------------------|------------------------|
| Account not found     | `account_id` does not exist      | `AccountNotFoundError` |
| Account closed        | Account is closed                | `AccountClosedError`   |
| Negative limit        | `limit < 0`                      | `ValueError`           |

### 2.8 `Bank.accrue_interest(account_id: int, rate: float) -> Transaction`

Applies interest to a savings account.  `amount = rate * balance`.
Returns the recorded `Transaction`.

| Failure mode          | Condition                      | Exception            |
|-----------------------|--------------------------------|----------------------|
| Account not found     | `account_id` does not exist    | `AccountNotFoundError` |
| Account closed        | Account is closed              | `AccountClosedError` |
| Not a savings account | `kind != 'savings'`            | `SavingsOnlyError`   |
| Invalid rate          | `rate < 0 or rate > 1`         | `InvalidRateError`   |

### 2.9 `Bank.statement(account_id: int) -> dict`

Returns a statement dict for the account:

```python
{
    'opening': 0.0,                      # initial balance at account creation
    'closing': <current_balance>,         # balance as of now
    'transactions': [<Transaction>, ...], # all transactions, in order
}
```

Works on closed accounts (closing will be 0.0).

| Failure mode          | Condition                     | Exception              |
|-----------------------|-------------------------------|------------------------|
| Account not found     | `account_id` does not exist   | `AccountNotFoundError` |

### 2.10 `Bank.total_assets() -> float`

Sum of all open accounts' balances.  Never raises.

### 2.11 `Bank.close_account(account_id: int) -> None`

Closes an account.  Only succeeds when `balance == 0`.  Records a `close`
transaction for audit.  After closing, the account is frozen (no deposits,
withdrawals, transfers, or interest).

| Failure mode          | Condition                         | Exception               |
|-----------------------|-----------------------------------|-------------------------|
| Account not found     | `account_id` does not exist       | `AccountNotFoundError`  |
| Account already closed| Account is already closed          | `AccountClosedError`    |
| Non-zero balance      | `balance != 0`                    | `NonZeroBalanceError`   |

---

## 3. Error Hierarchy (`_errors.py`)

```
BankError (base)
├── AccountNotFoundError
├── AccountClosedError
├── InvalidAmountError
├── InsufficientFundsError
├── InvalidKindError
├── DailyWithdrawLimitExceededError
├── SavingsOnlyError
├── InvalidRateError
├── NonZeroBalanceError
├── SameAccountTransferError
├── IdempotencyKeyConflictError
```

All public API errors inherit from `BankError`.  Callers may catch
`BankError` to handle any application-level failure.

---

## 4. Daily Withdraw Limit

- The limit is *per calendar day* (UTC date of `date.today()`).
- On each withdraw or transfer-from, the system checks whether `today !=
  account.daily_limit_date` and resets `daily_withdrawn_today` to 0 if so.
- Both direct `withdraw()` calls and the source side of `transfer()` count
  toward the limit.
- Setting a new limit via `set_daily_withdraw_limit()` resets the
  today-withdrawn counter.

---

## 5. Idempotency

- `transfer()` accepts an optional `idempotency_key` string.
- When provided and the key already exists with matching parameters
  (`from_id`, `to_id`, `amount`), the stored result is returned and no
  state change occurs.
- When the key already exists with *mismatched* parameters,
  `IdempotencyKeyConflictError` is raised.
- Idempotency keys are stored indefinitely for the lifetime of the `Bank`
  instance.

---

## 6. Module Architecture

```
bank/                   # Package root
├── __init__.py         # Public exports: Bank, BankError hierarchy
├── _errors.py          # Exception class hierarchy
├── _models.py          # Account, Transaction dataclasses
├── _bank.py            # Bank class: all public methods
```

- `__init__.py` re-exports `Bank` and all public error types.
- `_errors.py`, `_models.py`, `_bank.py` are *private* — their names start
  with underscore to signal that they are implementation details.
- The `Bank` class in `_bank.py` is the sole orchestrator.  It composes
  `Account` and `Transaction` instances and delegates to private helpers for
  validation, daily-limit checks, and transaction recording.
- No module imports from sibling modules except through `__init__.py`  →
  `_bank.py` imports `_errors.py` and `_models.py` directly.

---

## 7. Edge Cases & Design Decisions

1. **Floating-point amounts**: amounts are `float`.  `close_account` checks
   `balance == 0` exactly.  Interest is computed as `rate * balance` (no
   artificial rounding).
2. **Concurrency**: not thread-safe by default.  This is an in-memory
   single-threaded service.
3. **Statement scope**: `statement()` covers the full account lifetime
   (opening = 0, closing = current balance, all transactions).
4. **Closed accounts**: `deposit`, `withdraw`, `transfer`,
   `set_daily_withdraw_limit`, and `accrue_interest` reject closed accounts.
   `balance`, `history`, and `statement` remain accessible.
5. **`close_account` audit**: a close-type transaction (amount=0) is recorded
   to preserve an immutable record of the closure event.
