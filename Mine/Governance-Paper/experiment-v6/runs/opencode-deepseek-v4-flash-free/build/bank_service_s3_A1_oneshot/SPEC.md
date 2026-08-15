# Bank Service — Specification

## 1. Overview

An in-memory multi-account banking service written in Python. Exposes a single
top-level import: `from bank import Bank`.

All monetary values use `decimal.Decimal` for exact arithmetic. The system
supports two account kinds: **checking** and **savings**. Savings accounts earn
interest; checking accounts do not. Every balance-changing operation produces
a persistent transaction record that feeds the audit trail (history, statement).

---

## 2. Data Model

### Account

| Field                  | Type                | Description                                      |
|------------------------|---------------------|--------------------------------------------------|
| `id`                   | `str`               | UUID v4, auto-generated on creation              |
| `owner`                | `str`               | Account holder name (non-empty)                  |
| `kind`                 | `str`               | `"checking"` or `"savings"`                      |
| `balance`              | `Decimal`           | Current balance, always non-negative             |
| `daily_withdraw_limit` | `Decimal` or `None` | Per-day withdrawal ceiling; `None` = unrestricted |
| `is_open`              | `bool`              | `True` while the account is active               |
| `created_at`           | `datetime`          | UTC timestamp of account creation                |
| `closed_at`            | `datetime` or `None`| UTC timestamp of closure (`None` while open)     |

### Transaction Record

Returned by `history()` and `statement()`. Stored per account in insertion
order.

| Field            | Type       | Description                                     |
|------------------|------------|-------------------------------------------------|
| `id`             | `str`      | UUID v4, auto-generated                         |
| `type`           | `str`      | One of: `deposit`, `withdrawal`, `transfer_in`, `transfer_out`, `interest` |
| `amount`         | `Decimal`  | Absolute amount of the operation                |
| `balance_before` | `Decimal`  | Balance immediately before the operation        |
| `balance_after`  | `Decimal`  | Balance immediately after the operation         |
| `timestamp`      | `datetime` | UTC timestamp                                   |
| `description`    | `str`      | Human-readable description, includes counterparty for transfers |

### Idempotency Record

Transfers can supply an optional `idempotency_key`. The bank stores a mapping
from key → `(from_id, to_id, amount, timestamp)`. Replaying the same key with
identical parameters is a safe no-op that returns success. Replaying the same
key with *different* parameters raises `IdempotencyConflictError`.

---

## 3. Public API

### `Bank()`

Construct an empty bank with no accounts.

---

### `open_account(owner, kind='checking') -> str`

Open a new account.

| Param   | Type   | Valid values                       |
|---------|--------|------------------------------------|
| `owner` | `str`  | Non-empty, non-whitespace          |
| `kind`  | `str`  | `"checking"` or `"savings"`        |

- **Returns** the new account ID (UUID string).
- **Raises** `ValueError` if `owner` is empty/blank, or `kind` is invalid.

---

### `deposit(account_id, amount)`

Add funds to an open account.

| Param        | Type                          |
|--------------|-------------------------------|
| `account_id` | `str`                         |
| `amount`     | `int`, `float`, `str`, `Decimal` (must be > 0) |

- `amount` is converted to `Decimal` via `str()` to avoid float drift.
- **Raises** `AccountNotFoundError` if the ID does not exist.
- **Raises** `AccountClosedError` if the account is closed.
- **Raises** `ValueError` if `amount <= 0`.
- Records one `deposit` transaction.

---

### `withdraw(account_id, amount)`

Remove funds from an open account.

| Param        | Type                          |
|--------------|-------------------------------|
| `account_id` | `str`                         |
| `amount`     | `int`, `float`, `str`, `Decimal` (must be > 0) |

- Checks the daily withdrawal limit (see §4).
- **Raises** `AccountNotFoundError`, `AccountClosedError`, `ValueError`.
- **Raises** `InsufficientFundsError` if `balance < amount`.
- **Raises** `DailyLimitExceededError` if `amount` would exceed the daily ceiling.
- Records one `withdrawal` transaction.

---

### `balance(account_id) -> Decimal`

Return the current balance.

- **Raises** `AccountNotFoundError`.

---

### `transfer(from_id, to_id, amount, idempotency_key=None)`

Move funds between two open accounts atomically.

| Param              | Type                          |
|--------------------|-------------------------------|
| `from_id`          | `str`                         |
| `to_id`            | `str`                         |
| `amount`           | `int`, `float`, `str`, `Decimal` (must be > 0) |
| `idempotency_key`  | `str` or `None`               |

- Records a `transfer_out` on the source and `transfer_in` on the destination.
- `from_id` and `to_id` must be different.
- Checks daily withdrawal limit on the source account.
- **Raises** `AccountNotFoundError`, `AccountClosedError`, `ValueError`,
  `InsufficientFundsError`, `DailyLimitExceededError`.
- **Raises** `ValueError` if `from_id == to_id`.
- **Raises** `IdempotencyConflictError` if the same `idempotency_key` was used
  with different parameters.
- If `idempotency_key` is provided and the exact same transfer was already done,
  the method is a safe no-op (returns without error, no duplicate transactions).

---

### `history(account_id) -> list[dict]`

Return every transaction record for an account, in chronological order.

- **Raises** `AccountNotFoundError`.
- Returns a (possibly empty) list of dicts with keys: `id`, `type`, `amount`,
  `balance_before`, `balance_after`, `timestamp`, `description`.

---

### `set_daily_withdraw_limit(account_id, limit)`

Set or remove the per-day withdrawal ceiling.

| Param        | Type                          |
|--------------|-------------------------------|
| `account_id` | `str`                         |
| `limit`      | `int`, `float`, `str`, `Decimal`, or `None` |

- `None` removes the limit (unlimited daily withdrawals).
- A non‑negative `Decimal` sets a ceiling that applies to all withdrawals and
  transfers-out on that calendar day (UTC).
- **Raises** `AccountNotFoundError`, `ValueError` if limit is negative.

---

### `accrue_interest(account_id, rate)`

Apply interest to a savings account.

| Param        | Type                          |
|--------------|-------------------------------|
| `account_id` | `str`                         |
| `rate`       | `int`, `float`, `str`, `Decimal` |

- `rate` is a multiplier (e.g., `0.05` = 5%). Interest = `rate × current_balance`.
- Only allowed on savings accounts.
- **Raises** `AccountNotFoundError`, `AccountClosedError`.
- **Raises** `OperationNotAllowedError` if the account kind is `"checking"`.
- **Raises** `ValueError` if rate is negative.

---

### `statement(account_id) -> dict`

Return a summary of the account's activity across its entire lifetime.

```python
{
    'opening': Decimal,       # 0 (every account opens at zero)
    'closing': Decimal,       # current balance
    'transactions': [ ... ],  # same as history()
}
```

- **Raises** `AccountNotFoundError`.

---

### `total_assets() -> Decimal`

Return the sum of all *open* account balances.

- Never raises an error. Returns `Decimal('0')` when no accounts exist.

---

### `close_account(account_id)`

Close an account permanently.

- Allowed **only** when balance is exactly `0`.
- Sets `is_open = False` and records `closed_at`.
- **Raises** `AccountNotFoundError`.
- **Raises** `BalanceNotZeroError` if the balance is non-zero.

---

## 4. Edge Cases & Failure Modes

| Scenario | Behaviour |
|----------|-----------|
| Deposit zero / negative amount | `ValueError` |
| Withdraw zero / negative amount | `ValueError` |
| Transfer zero / negative amount | `ValueError` |
| Negative interest rate | `ValueError` |
| `owner` is empty / whitespace | `ValueError` |
| `kind` is not `checking` or `savings` | `ValueError` |
| `limit` is negative in `set_daily_withdraw_limit` | `ValueError` |
| Operate on a non-existent account | `AccountNotFoundError` |
| Operate on a closed account | `AccountClosedError` |
| Withdraw / transfer more than the balance | `InsufficientFundsError` |
| Withdraw / transfer exceeds daily limit | `DailyLimitExceededError` |
| Interest on a checking account | `OperationNotAllowedError` |
| Close account with non‑zero balance | `BalanceNotZeroError` |
| Transfer from and to the same account | `ValueError` |
| Re‑use `idempotency_key` with different params | `IdempotencyConflictError` |
| Re‑use `idempotency_key` with identical params | Safe no-op (success) |
| `total_assets()` with no accounts | `Decimal('0')` |
| `history()` / `statement()` on account with no activity | Empty / zero-opening |

### Daily withdrawal limit algorithm

On every `withdraw` or `transfer`:
1. Gather all `withdrawal` and `transfer_out` transactions for the *source*
   account whose `timestamp.date()` equals the current UTC date.
2. Sum their `amount` fields.
3. If the sum + the requested `amount` exceeds the limit, reject with
   `DailyLimitExceededError`.

This automatically resets each calendar day because the scan is date-aware.

---

## 5. Module Structure

```
bank/
  __init__.py      # Imports and exposes Bank
  exceptions.py    # Custom exception hierarchy
  bank.py          # Account dataclass + Bank class
SPEC.md            # This document
```

### Module responsibilities

| Module          | Role |
|-----------------|------|
| `bank/__init__.py` | Re‑exports `Bank` from `bank.bank` so `from bank import Bank` works. |
| `bank/exceptions.py` | Defines `BankError` (base), `AccountNotFoundError`, `AccountClosedError`, `InsufficientFundsError`, `DailyLimitExceededError`, `OperationNotAllowedError`, `BalanceNotZeroError`, `IdempotencyConflictError`. |
| `bank/bank.py` | Defines the `Account` dataclass and the `Bank` class with all public methods and private helpers. |

### Internal helpers (private)

- `_to_decimal(value)` — converts `int`/`float`/`str`/`Decimal` to `Decimal`.
- `_require_open(account_id)` — lookup + open‑guard, raises on failure.
- `_record_transaction(account_id, type, amount, balance_before, description)` —
  builds and stores a transaction record.
- `_today_withdrawal_sum(account_id)` — scans today's withdrawals for limit
  enforcement.

---

## 6. Design Decisions

1. **Decimal, never float.** All amounts stored and returned as
   `decimal.Decimal`. Input floats are losslessly converted via `Decimal(str(x))`.

2. **Transactions stored per account.** Each account maintains its own ordered
   list. This keeps `history()` and `statement()` efficient and trivially
   ordered.

3. **Daily limit derived from history, not a separate counter.** This avoids
   stale state and naturally resets each calendar day without a background job.

4. **No persistence.** Everything lives in memory. Restarting the process
   destroys all data.

5. **Idempotency for transfers only.** Deposit/withdraw are inherently
   idempotent in this model (they always add/subtract the same amount), but
   the spec only requires idempotency for `transfer`.
