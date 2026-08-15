# Bank — In-Memory Multi-Account Banking Service

## Data Model

### Account
| Field                  | Type         | Description                                           |
|------------------------|--------------|-------------------------------------------------------|
| account_id             | int          | Auto-incremented unique identifier                    |
| owner                  | str          | Account holder name (non-empty)                       |
| kind                   | str          | `'checking'` or `'savings'`                           |
| balance                | Decimal      | Current balance (never negative)                      |
| created_at             | datetime     | Timestamp of account creation                         |
| closed_at              | datetime\|None | Timestamp of closure, if closed                     |
| daily_withdraw_limit   | Decimal\|None | Per-day withdrawal cap, or None for unlimited        |
| withdrawn_today        | Decimal      | Amount withdrawn so far today (resets daily)          |
| withdraw_reset_date    | date         | Last date the daily counter was reset                 |

Invariants:
- `balance >= 0` always.
- `kind in {'checking', 'savings'}`.
- A closed account (`closed_at is not None`) rejects all operations except `balance()` and `history()`.
- `withdrawn_today` is reset to `0` when the system date advances past `withdraw_reset_date`.

### TransactionRecord
| Field               | Type         | Description                                    |
|---------------------|--------------|------------------------------------------------|
| id                  | int          | Auto-incremented unique identifier             |
| account_id          | int          | The account this transaction belongs to        |
| type                | str          | `'deposit'`, `'withdrawal'`, `'transfer_out'`, `'transfer_in'`, `'interest'`, `'fee'`, `'closure_transfer'` |
| amount              | Decimal      | Absolute value of the amount involved          |
| balance_snapshot    | Decimal      | Account balance immediately after this tx      |
| timestamp           | datetime     | When the transaction occurred                  |
| description         | str          | Human-readable description                    |
| related_account_id  | int\|None    | Counterparty account, if applicable            |
| idempotency_key     | str\|None    | Key that makes a transfer idempotent           |

### IdempotencyRecord
| Field             | Type      | Description                               |
|-------------------|-----------|-------------------------------------------|
| idempotency_key   | str       | Unique key                                |
| from_id           | int       | Source account                             |
| to_id             | int       | Destination account                        |
| amount            | Decimal   | Transferred amount                         |
| timestamp         | datetime  | When the original transfer was executed    |

---

## Public API (`bank.Bank`)

### `open_account(owner: str, kind: str = 'checking') -> int`
Opens a new account. Returns the new account ID.

| Failure mode                        | Exception              |
|-------------------------------------|------------------------|
| `owner` is empty or not a string    | `ValidationError`      |
| `kind` is not `'checking'` or `'savings'` | `ValidationError` |

---

### `deposit(account_id: int, amount: Decimal|int|float|str) -> Decimal`
Deposits funds. Returns the new balance.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |
| Account is closed                   | `AccountClosedError`        |
| `amount <= 0`                       | `ValidationError`           |

---

### `withdraw(account_id: int, amount: Decimal|int|float|str) -> Decimal`
Withdraws funds. Returns the new balance.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |
| Account is closed                   | `AccountClosedError`        |
| `amount <= 0`                       | `ValidationError`           |
| `balance < amount`                  | `InsufficientFundsError`    |
| Exceeds daily withdraw limit        | `DailyLimitExceededError`   |

---

### `balance(account_id: int) -> Decimal`
Returns the current balance. Works even on closed accounts (last known balance).

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |

---

### `transfer(from_id: int, to_id: int, amount: Decimal|int|float|str, idempotency_key: str|None = None) -> dict`
Transfers funds between two accounts. Returns `{"from_new_balance": Decimal, "to_new_balance": Decimal}`.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `from_id` or `to_id` does not exist | `AccountNotFoundError`      |
| Either account is closed            | `AccountClosedError`        |
| `from_id == to_id`                  | `ValidationError`           |
| `amount <= 0`                       | `ValidationError`           |
| Source balance < amount             | `InsufficientFundsError`    |
| Source exceeds daily withdraw limit | `DailyLimitExceededError`   |

Idempotency: If `idempotency_key` is provided and matches a previously recorded transfer, the transfer is **not** re-executed. Instead, the previous result is returned. Idempotency keys are checked before any state mutation.

---

### `history(account_id: int) -> list[TransactionRecord]`
Returns all transactions for the account, ordered oldest-first. Works on closed accounts.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |

---

### `set_daily_withdraw_limit(account_id: int, limit: Decimal|int|float|str|None) -> None`
Sets the daily withdrawal cap. Pass `None` to remove the limit.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |
| Account is closed                   | `AccountClosedError`        |
| `limit < 0` (non-None)              | `ValidationError`           |

Note: Changing the limit does not reset `withdrawn_today`.

---

### `accrue_interest(account_id: int, rate: Decimal|float) -> Decimal`
Applies interest to a savings account. Returns the new balance.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |
| Account is closed                   | `AccountClosedError`        |
| Account is not a savings account    | `ValidationError`           |
| `rate < 0`                          | `ValidationError`           |

Formula: `interest = balance * rate`, balance increased by interest amount.

---

### `statement(account_id: int) -> dict`
Returns `{"opening": Decimal, "closing": Decimal, "transactions": list[TransactionRecord]}`.

- `opening` = balance immediately before the first recorded transaction (always `Decimal(0)`).
- `closing` = current balance.
- `transactions` = full history of the account.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |

---

### `total_assets() -> Decimal`
Sum of all open account balances. Returns `Decimal`.

---

### `close_account(account_id: int) -> None`
Closes an account. Only succeeds when `balance == 0`.

| Failure mode                        | Exception                   |
|-------------------------------------|-----------------------------|
| `account_id` does not exist         | `AccountNotFoundError`      |
| Account is already closed           | `AccountClosedError`        |
| `balance != 0`                      | `ValidationError`           |

---

## Exception Hierarchy

```
BankError (base, Exception)
├── AccountNotFoundError
├── AccountClosedError
├── InsufficientFundsError
├── DailyLimitExceededError
└── ValidationError
```

All exceptions carry a message string and can be caught via `BankError`.

---

## Module Architecture

```
bank/
├── __init__.py          # Public API: Bank class, imports all exceptions
├── _errors.py           # Custom exception hierarchy
├── _account.py          # Account dataclass (internal)
├── _transaction.py      # TransactionRecord & IdempotencyRecord dataclasses (internal)
└── _engine.py           # BankEngine — core state machine with all business logic
```

### `_engine.BankEngine`
- Owns the mutable state: `_accounts: dict[int, Account]`, `_next_account_id: int`, `_transactions: list[TransactionRecord]`, `_next_txn_id: int`, `_idempotency_store: dict[str, IdempotencyRecord]`
- Implements every public operation as a method, each performing validation before mutation.
- All monetary values are `Decimal` internally.

### `bank.Bank` (in `__init__.py`)
- Thin facade that owns a `BankEngine` instance and delegates to it.
- Public exceptions re-exported at the package root for `from bank import AccountNotFoundError, ...`.

---

## Internal Conventions

- All amounts use `decimal.Decimal` with default precision. Convert via `Decimal(str(v))` for floats, `Decimal(v)` for int/str.
- `_ensure_account_open(account_id)` — helper that raises `AccountNotFoundError` or `AccountClosedError`.
- `_ensure_positive_amount(amount)` — helper that raises `ValidationError`.
- `_reset_daily_counter_if_new_day(account)` — called before any withdrawal operation.
- Transactions are appended to a flat list but indexed by `account_id` for fast retrieval.
- Thread-safety is **not** guaranteed (in-memory, single-threaded).
