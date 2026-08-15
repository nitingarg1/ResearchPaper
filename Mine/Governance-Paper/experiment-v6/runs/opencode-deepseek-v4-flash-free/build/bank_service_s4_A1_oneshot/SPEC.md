# Bank Service Specification

## Overview

An in-memory multi-account banking service implemented as the `bank` Python package.
Exposes `Bank` as the top-level public API, importable via `from bank import Bank`.

---

## Data Model

### Account

| Field                | Type               | Description                                        |
|----------------------|--------------------|----------------------------------------------------|
| `account_id`         | `str` (UUID4)      | Globally unique, immutable identifier              |
| `owner`              | `str`              | Account holder name (non-empty)                    |
| `kind`               | `AccountType`      | `checking` or `savings`                            |
| `balance`            | `Decimal`          | Current balance, never negative                    |
| `daily_withdraw_limit` | `Decimal`        | Maximum total withdrawals allowed per calendar day |
| `daily_withdrawn`    | `Decimal`          | Sum of withdrawals today (reset on date change)    |
| `daily_date`         | `date`             | Date of last daily-limit reset                     |
| `is_open`            | `bool`             | `True` while active, `False` after close           |
| `created_at`         | `datetime`         | UTC timestamp of account creation                  |
| `closed_at`          | `datetime` or `None` | UTC timestamp of closure, if any                |

- `balance` is always >= 0. Overdrafts are prohibited.
- `daily_withdraw_limit` defaults to `Decimal('1000.00')`.
- `daily_withdrawn` resets to 0 whenever the current UTC date differs from `daily_date`.

### Transaction

| Field               | Type               | Description                                        |
|---------------------|--------------------|----------------------------------------------------|
| `transaction_id`    | `str` (UUID4)      | Globally unique, immutable identifier              |
| `account_id`        | `str`              | Account this transaction belongs to                |
| `type`              | `TransactionType`  | `deposit`, `withdrawal`, `transfer_in`, `transfer_out`, `interest`, `fee`, `closure_payout` |
| `amount`            | `Decimal`          | Absolute amount of the transaction (always > 0)    |
| `timestamp`         | `datetime`         | UTC datetime when the transaction occurred         |
| `balance_after`     | `Decimal`          | Account balance immediately after this transaction |
| `description`       | `str`              | Human-readable summary                             |
| `idempotency_key`   | `str` or `None`    | Optional caller-supplied idempotency key           |
| `related_account_id` | `str` or `None`   | Counterparty account for transfers                 |

---

## Public API

All amounts are `Decimal` (or compatible numeric — the implementation coerces via `Decimal`).
Fractional currency is limited to two decimal places; amounts are rejected otherwise.

### `Bank()`

Constructor. No arguments. Creates an empty bank.

### `open_account(owner: str, kind: str = 'checking') -> str`

Creates and returns a new account ID.

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| `owner` is not a non-empty string     | `ValidationError`                 |
| `kind` is not `'checking'` or `'savings'` | `ValidationError`           |

### `deposit(account_id: str, amount: Decimal) -> None`

Adds `amount` to the account balance. Creates a `deposit` transaction record.

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |
| Account is closed                     | `AccountClosedError`              |
| `amount` is not positive              | `ValidationError`                 |
| `amount` has more than 2 decimal places | `ValidationError`               |

### `withdraw(account_id: str, amount: Decimal) -> None`

Subtracts `amount` from the account balance. Creates a `withdrawal` transaction record.
Respects the daily withdrawal limit.

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |
| Account is closed                     | `AccountClosedError`              |
| `amount` is not positive              | `ValidationError`                 |
| `amount` has more than 2 decimal places | `ValidationError`               |
| Insufficient balance                  | `InsufficientFundsError`          |
| Daily withdrawal limit would be exceeded | `DailyLimitExceededError`      |

### `balance(account_id: str) -> Decimal`

Returns the current balance of the account.

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |

### `transfer(from_id: str, to_id: str, amount: Decimal, idempotency_key: str | None = None) -> None`

Atomically moves `amount` from one account to another. Creates two transaction records (one `transfer_out` on sender, one `transfer_in` on receiver).

If `idempotency_key` is provided and a prior transfer with the same key already succeeded, this is a no-op (the operation is idempotent).

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Either account does not exist         | `AccountNotFoundError`            |
| Either account is closed              | `AccountClosedError`              |
| `from_id == to_id`                    | `ValidationError`                 |
| `amount` is not positive              | `ValidationError`                 |
| `amount` has more than 2 decimal places | `ValidationError`               |
| Sender has insufficient balance       | `InsufficientFundsError`          |
| Sender's daily limit would be exceeded| `DailyLimitExceededError`         |

### `history(account_id: str) -> list[dict]`

Returns all transaction records for an account, in chronological order, as plain dicts.
Does not raise on closed accounts (returns the full history).

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |

### `set_daily_withdraw_limit(account_id: str, limit: Decimal) -> None`

Sets the maximum total withdrawals allowed per calendar day.

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |
| Account is closed                     | `AccountClosedError`              |
| `limit` is negative                   | `ValidationError`                 |
| `limit` has more than 2 decimal places | `ValidationError`               |

Setting a limit of `0` effectively blocks all withdrawals. A limit of `Decimal('Infinity')` removes the cap.

### `accrue_interest(account_id: str, rate: Decimal) -> None`

Applies interest to a savings account: `balance += floor(balance * rate, 2)`.
Creates an `interest` transaction record.

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |
| Account is closed                     | `AccountClosedError`              |
| Account is not a savings account      | `ValidationError`                 |
| `rate` is negative                    | `ValidationError`                 |

Interest is rounded *down* (floor) to 2 decimal places, ensuring the bank never credits more than earned.

### `statement(account_id: str) -> dict`

Returns a dict:
```python
{
    'opening': Decimal,       # balance at start of the statement period (account creation)
    'closing': Decimal,       # current balance
    'transactions': [dict]    # full history, same as history()
}
```

For this version the statement covers the entire lifetime of the account.

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |

### `total_assets() -> Decimal`

Returns the sum of all open account balances. Closed accounts are excluded.

### `close_account(account_id: str) -> None`

Marks the account as closed. The account must have a balance of exactly zero.
A `closure_payout` transaction is written with the final balance (which must be 0).

| Failure mode                          | Exception                         |
|---------------------------------------|-----------------------------------|
| Account does not exist                | `AccountNotFoundError`            |
| Account is already closed             | `AccountClosedError`              |
| Balance is not zero                   | `ValidationError`                 |

---

## Module Architecture

```
bank/
  __init__.py     # Exports Bank class; from bank import Bank
  constants.py    # AccountType, TransactionType enums
  exceptions.py   # All custom exception classes
  models.py       # Account and Transaction dataclasses
  bank.py         # Bank class — the public API implementation
```

### Module Responsibilities

| Module         | Responsibility                                              |
|----------------|-------------------------------------------------------------|
| `constants.py` | Enum definitions (`AccountType`, `TransactionType`)         |
| `exceptions.py`| `BankError` base, `AccountNotFoundError`, `AccountClosedError`, `InsufficientFundsError`, `DailyLimitExceededError`, `ValidationError` |
| `models.py`    | `Account` dataclass with fields and helpers; `Transaction` dataclass with `to_dict()` |
| `bank.py`      | `Bank` class: account store, transaction store, public methods, internal helpers |

---

## Concurrency

This is an in-memory service. All public methods acquire a `threading.Lock` per operation to provide thread-safety.

## Decimal Arithmetic

All monetary values use `Decimal` with `ROUND_DOWN` (floor) rounding and `Decimal('0.01')` quantize for display. Arithmetic uses `Decimal` throughout to avoid floating-point errors.

## Error Hierarchy

```
BankError (base, extends Exception)
├── AccountNotFoundError
├── AccountClosedError
├── InsufficientFundsError
├── DailyLimitExceededError
└── ValidationError
```
