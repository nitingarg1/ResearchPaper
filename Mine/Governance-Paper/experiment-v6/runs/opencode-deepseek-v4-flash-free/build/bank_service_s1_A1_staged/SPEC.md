# Bank — In-Memory Multi-Account Banking Service

## Overview

A Python package (`bank/`) implementing an in-memory multi-account banking service.
All data lives in process memory and is lost on process exit. The package exposes
a single top-level import: `from bank import Bank`.

---

## Package Structure

```
bank/
├── __init__.py       # Re-exports Bank class and common exception types
├── exceptions.py     # Custom exception hierarchy
├── models.py         # Data models: Account, Transaction, IdempotencyRecord, enums
├── validation.py     # Pure-function input validators
├── accounts.py       # AccountRepository — in-memory account store
├── ledger.py         # Ledger — transaction history, daily-withdrawal tracking
├── operations.py     # Stateless operation orchestrators (business logic)
└── bank.py           # Bank class — public API, ties everything together
```

### Module Dependency Graph

```
bank.py
  └── operations.py
        ├── validation.py  (input sanity checks)
        ├── accounts.py    (account CRUD)
        └── ledger.py      (transaction recording + daily-limit tracking)

  exceptions.py  (imported by all modules)
  models.py      (imported by all modules)
```

No circular imports.

---

## Data Model (`models.py`)

### Enums

```python
class AccountKind(enum.Enum):
    CHECKING = "checking"
    SAVINGS   = "savings"

class TransactionType(enum.Enum):
    OPENING     = "opening"
    DEPOSIT     = "deposit"
    WITHDRAWAL  = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT= "transfer_out"
    INTEREST    = "interest"
    CLOSING     = "closing"
```

### Dataclasses

```python
@dataclass
class Account:
    account_id: str                     # UUID string, auto-generated
    owner: str                          # non-empty
    kind: AccountKind
    balance: Decimal                    # always ≥ 0, quantized to 0.01
    daily_withdraw_limit: Decimal | None  # None = unlimited
    is_closed: bool
    created_at: datetime
    closed_at: datetime | None

@dataclass
class Transaction:
    transaction_id: str                 # UUID string, auto-generated
    account_id: str
    type: TransactionType
    amount: Decimal                     # always positive; direction conveyed by type
    balance_before: Decimal
    balance_after: Decimal
    timestamp: datetime
    related_account_id: str | None      # transfer partner; None otherwise
    idempotency_key: str | None
    description: str | None

@dataclass
class IdempotencyRecord:
    idempotency_key: str
    from_id: str
    to_id: str
    amount: Decimal
    timestamp: datetime
```

---

## Exception Hierarchy (`exceptions.py`)

```
BankError                              (base; extends Exception)
├── OwnerRequiredError                 owner is empty
├── AccountNotFoundError               account_id does not exist
├── AccountClosedError                 operation on a closed account
├── InvalidAmountError                 amount ≤ 0, or >2 decimal places
├── InsufficientFundsError             balance < requested amount
├── DailyLimitExceededError            daily withdraw limit exceeded
├── InvalidAccountKindError            operation not allowed for this kind
├── SameAccountTransferError           from_id == to_id
├── DuplicateIdempotencyError          key reused with different parameters
└── CannotCloseWithBalanceError        balance ≠ 0 on close
```

Every exception carries a human-readable `.message` string.

---

## Validation Rules (`validation.py`)

All validation functions return `None` on success and raise the appropriate
`BankError` subclass on failure.

| Rule | Triggered By | Error |
|------|-------------|-------|
| `owner` must be a non-empty `str` | `open_account` | `OwnerRequiredError` |
| `kind` must be `"checking"` or `"savings"` (case-sensitive) | `open_account` | `InvalidAccountKindError` |
| `amount` must be a valid numeric type (`int│float│str│Decimal`) | any operation taking an amount | `InvalidAmountError` |
| `amount` > 0 | any operation taking an amount | `InvalidAmountError` |
| `amount` has ≤ 2 decimal places after quantization | any operation taking an amount | `InvalidAmountError` |
| `rate` ≥ 0 | `accrue_interest` | `InvalidAmountError` |
| `daily_withdraw_limit` ≥ 0 (or `None`) | `set_daily_withdraw_limit` | `InvalidAmountError` |
| Account must exist | any operation with `account_id` | `AccountNotFoundError` |
| Account must NOT be closed | all mutating operations | `AccountClosedError` |
| `amount` ≤ `account.balance` | `withdraw`, `transfer` (from side) | `InsufficientFundsError` |
| `amount` + today's withdrawals ≤ limit (if set) | `withdraw`, `transfer` (from side) | `DailyLimitExceededError` |
| `from_id` ≠ `to_id` | `transfer` | `SameAccountTransferError` |
| `account.kind == SAVINGS` | `accrue_interest` | `InvalidAccountKindError` |
| `account.balance == 0` | `close_account` | `CannotCloseWithBalanceError` |

### Amount Normalization

1. Accept `int│float│str│Decimal`.
2. Convert `int` → `Decimal(str(n))`.
3. Convert `float` → `Decimal(str(f))` (avoids float-representation artifacts).
4. Convert `str` → `Decimal(s)`.
5. Quantize to `Decimal("0.01")` via `amount.quantize(Decimal("0.01"))`.
6. If `amount != quantized_amount` **before** quantization (i.e. more than 2 decimal places), raise `InvalidAmountError`.
7. Store/use the quantized value everywhere.

### Transfer Idempotency

When `idempotency_key` is provided:

1. Check the idempotency store (a `dict[str, IdempotencyRecord]` on the `Bank` instance).
2. **Key not found:** execute the transfer fresh; record `(key, from_id, to_id, amount, timestamp)`.
3. **Key found with identical** `(from_id, to_id, amount)`: return the original two `Transaction` records without re-executing. This is **not an error** — the caller is safely retrying.
4. **Key found with different** `(from_id, to_id, amount)`: raise `DuplicateIdempotencyError`.

### Daily Withdraw Limit

- Tracking key: `(account_id, UTC_date)`.
- Accumulates the sum of all `WITHDRAWAL` and `TRANSFER_OUT` amounts for that calendar day.
- If `daily_withdraw_limit` is `None`, no check is performed (unlimited).
- If set, `accumulated_today + requested_amount ≤ limit` must hold, otherwise `DailyLimitExceededError`.

---

## Public API (`bank.py` — the `Bank` class)

All monetary parameters accept `int│float│str│Decimal` and are normalized to
`Decimal` quantized to 0.01 by the validation layer. `Bank()` takes no arguments.

### `open_account(owner: str, kind: str = "checking") -> str`

Create a new account. Returns the new `account_id` (UUID string).

- Generates UUID, creates `Account` with `balance=0`, records an `OPENING` transaction.
- **Raises:** `OwnerRequiredError`, `InvalidAccountKindError`.

### `deposit(account_id: str, amount: Decimal | int | float | str) -> Transaction`

Deposit funds. Adds to balance, records `DEPOSIT` transaction.

- **Raises:** `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`.

### `withdraw(account_id: str, amount: Decimal | int | float | str) -> Transaction`

Withdraw funds. Subtracts from balance, records `WITHDRAWAL` transaction.

- **Raises:** `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`, `InsufficientFundsError`, `DailyLimitExceededError`.

### `balance(account_id: str) -> Decimal`

Return the current balance. Allowed on closed accounts.

- **Raises:** `AccountNotFoundError`.

### `transfer(from_id: str, to_id: str, amount: Decimal | int | float | str, idempotency_key: str | None = None) -> tuple[Transaction, Transaction]`

Transfer between two accounts. Debits `from_id`, credits `to_id`.
Returns `(outgoing_txn, incoming_txn)`.

- Applies daily-limit check against `from_id`.
- If `idempotency_key` matches a prior identical transfer, returns original records.
- **Raises:** `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`, `InsufficientFundsError`, `SameAccountTransferError`, `DailyLimitExceededError`, `DuplicateIdempotencyError`.

### `history(account_id: str) -> list[Transaction]`

All transactions for an account, chronological order. Allowed on closed accounts.

- **Raises:** `AccountNotFoundError`.

### `set_daily_withdraw_limit(account_id: str, limit: Decimal | int | float | str | None)`

Set or clear the daily withdrawal limit.

- `None` clears the limit.
- `limit ≥ 0` sets it.
- **Raises:** `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`.

### `accrue_interest(account_id: str, rate: Decimal | int | float | str) -> Transaction`

Accrue interest on a **savings** account.

- `interest = balance * rate`, quantized to `0.01` with `ROUND_HALF_EVEN`.
- Adds interest to balance, records `INTEREST` transaction.
- **Raises:** `AccountNotFoundError`, `AccountClosedError`, `InvalidAmountError`, `InvalidAccountKindError`.

### `statement(account_id: str) -> dict`

Return a statement dict:

```python
{
    "opening": Decimal("0.00"),         # opening balance (always 0 for whole-life statement)
    "closing": Decimal("150.00"),       # current balance
    "transactions": [Transaction, ...]  # full history in order
}
```

Allowed on closed accounts.

- **Raises:** `AccountNotFoundError`.

### `total_assets() -> Decimal`

Sum of `account.balance` for all **non-closed** accounts. Returns `Decimal("0.00")`
if no accounts exist.

- Never raises.

### `close_account(account_id: str) -> None`

Close an account with zero balance.

- Sets `is_closed=True`, `closed_at=now`, records `CLOSING` transaction.
- **Raises:** `AccountNotFoundError`, `AccountClosedError` (already closed), `CannotCloseWithBalanceError`.

---

## Edge Cases

| Scenario | Behaviour |
|----------|-----------|
| `amount=0` | `InvalidAmountError` |
| `amount<0` | `InvalidAmountError` |
| `amount` with >2 decimal places | `InvalidAmountError` |
| Withdrawal exactly matching balance | Allowed; balance becomes 0 |
| Transfer exactly matching balance | Allowed; from balance becomes 0 |
| `from_id == to_id` | `SameAccountTransferError` |
| Duplicate idempotent key, identical args | Return original records silently |
| Duplicate idempotent key, different args | `DuplicateIdempotencyError` |
| `daily_withdraw_limit=None` | No limit enforcement |
| `daily_withdraw_limit=0` | Any withdrawal blocked (0 + amount > 0) |
| `set_daily_withdraw_limit(..., None)` | Clears limit |
| Interest on checking | `InvalidAccountKindError` |
| Interest with `rate=0` | Allowed; records INTEREST (amount=0) |
| Close with balance ≠ 0 | `CannotCloseWithBalanceError` |
| Close already-closed account | `AccountClosedError` |
| Deposit/withdraw/transfer on closed account | `AccountClosedError` |
| `open_account(owner="")` | `OwnerRequiredError` |
| `open_account(owner="  ")` | Allowed (non-empty string with whitespace) |
| `total_assets()` with no accounts | `Decimal("0.00")` |
| Float input like `10.14` | Converted losslessly via `Decimal(str(10.14))` |
| Float input like `0.1 + 0.2` | `Decimal(str(0.1 + 0.2))` → `Decimal("0.30000000000000004")` → `InvalidAmountError` (>2 dp) |

---

## Internal State Structures

```
AccountRepository (on Bank instance via operations.py)
├── _accounts: dict[str, Account]        # account_id → Account

Ledger (on Bank instance via operations.py)
├── _transactions: dict[str, list[Transaction]]  # account_id → ordered list
├── _daily_withdrawals: dict[tuple[str, date], Decimal]  # (account_id, date) → sum

Bank
├── _idempotency: dict[str, IdempotencyRecord]   # idempotency_key → record
├── _operations: OperationsFacade                  # delegates to repository + ledger
```

The Bank class holds references to a single `AccountRepository` instance and a
single `Ledger` instance. `OperationsFacade` (in `operations.py`) is a thin
stateless coordination layer that receives the repository and ledger as arguments.

---

## Internal Execution Flow

Every mutating public method follows this sequence in `operations.py`:

1. **Resolve accounts** — Look up by `account_id` in `AccountRepository`; raise `AccountNotFoundError` if missing.
2. **Validate state (closed)** — Check `is_closed` on each account; raise `AccountClosedError`.
3. **Validate inputs** — Call `validation.py` helpers (amount > 0, kind check, limit check, etc.).
4. **Compute** — Calculate new balances, interest, etc.
5. **Persist balances** — Update `Account.balance` in `AccountRepository`.
6. **Record transactions** — Create `Transaction` record(s) in `Ledger._transactions`.
7. **Track limits** — Update `Ledger._daily_withdrawals` accumulator.
8. **Track idempotency** — Write `IdempotencyRecord` to `Bank._idempotency`.
9. **Return** — Return transaction record(s), balance, or statement dict.

---

## `__init__.py` Exports

```python
from bank.bank import Bank
from bank.exceptions import (
    BankError,
    AccountNotFoundError,
    AccountClosedError,
    InvalidAmountError,
    InsufficientFundsError,
    DailyLimitExceededError,
    InvalidAccountKindError,
    SameAccountTransferError,
    DuplicateIdempotencyError,
    CannotCloseWithBalanceError,
    OwnerRequiredError,
)
```

---

## Concurrency

Not required. Single-threaded only.

## Precision & Rounding

- All `Decimal` values are quantized to `Decimal("0.01")` using `ROUND_HALF_EVEN` (banker's rounding).
- Interest: `(balance * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)`.
