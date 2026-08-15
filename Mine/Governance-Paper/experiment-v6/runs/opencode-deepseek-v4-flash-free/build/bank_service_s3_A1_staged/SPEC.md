# Bank — Specification

## 1. Overview

An in-memory multi-account banking service implemented as a Python package `bank`.
The top-level entry point is `from bank import Bank`.  All state lives in memory
(dicts, lists, etc.) and is lost when the process exits.

---

## 2. Data Model

### 2.1 Account

| Field                 | Type      | Notes                                                |
|-----------------------|-----------|------------------------------------------------------|
| `account_id`          | `int`     | Auto-incrementing, unique, immutable once assigned    |
| `owner`               | `str`     | Non-empty, trimmed of whitespace                      |
| `kind`                | `str`     | `"checking"` or `"savings"`; case-sensitive           |
| `balance`             | `Decimal` | Never negative at rest; zero by default (see §4.2)    |
| `daily_withdraw_limit`| `Decimal` | `None` means unlimited; individual cap, not aggregate |
| `withdrawn_today`     | `Decimal` | Reset each "banking day" (see §5.2)                   |
| `open`                | `bool`    | `True` initially; `False` after close_account         |
| `created_at`          | `float`   | `time.time()` at creation                             |

### 2.2 Transaction

Every mutation of an account's balance produces exactly one `Transaction` record
appended to that account's history list.

| Field            | Type      | Notes                                                     |
|------------------|-----------|-----------------------------------------------------------|
| `txn_id`         | `int`     | Global auto-incrementing sequence number                   |
| `account_id`     | `int`     | Which account this record belongs to                       |
| `type`           | `str`     | One of: `deposit`, `withdraw`, `transfer_in`, `transfer_out`, `interest`, `fee`, `close` |
| `amount`         | `Decimal` | Signed (positive for in, negative for out)                 |
| `balance_before` | `Decimal` | Balance before this transaction was applied                |
| `balance_after`  | `Decimal` | Balance after this transaction was applied                 |
| `timestamp`      | `float`   | `time.time()`                                              |
| `description`    | `str`     | Human-readable summary of the operation                    |
| `idempotency_key`| `str|None`| Only `transfer` may carry this; see §4.7                  |

### 2.3 Statement

A point-in-time snapshot returned as a plain `dict`:

```python
{
    "opening":       Decimal,   # balance at start of period (or account opening)
    "closing":       Decimal,   # current balance
    "transactions":  [Transaction, ...],  # all txn records for that account
}
```

The `statement()` method always returns *all* transactions for the account's
lifetime (the "opening" balance is the initial 0).  No time-windowing is
required in v1.

### 2.4 Global State (owned by `Bank`)

- `accounts`: `dict[int, Account]`
- `transactions`: `dict[int, list[Transaction]]` (keyed by `account_id`)
- `_next_account_id`: `int` starts at 1, increments
- `_next_txn_id`: `int` starts at 1, increments
- `_idempotency_cache`: `dict[str, int]` maps idempotency_key → `transaction_id`

---

## 3. Module Layout

```
bank/
  __init__.py          # exports Bank
  accounts.py          # Account dataclass / namedtuple
  transactions.py      # Transaction dataclass / namedtuple
  bank.py              # Bank class with all public methods
  exceptions.py        # All custom exception classes
  validation.py        # Input-validation helpers
```

### 3.1 Module responsibilities

| Module          | Responsibility                                                |
|-----------------|--------------------------------------------------------------|
| `__init__.py`   | `from bank.bank import Bank`                                 |
| `accounts.py`   | `Account` dataclass with `frozen=True` (or similar)          |
| `transactions.py` | `Transaction` dataclass with `frozen=True` (or similar)    |
| `bank.py`       | `Bank` class containing all public API methods + private helpers |
| `exceptions.py` | `BankError` (base), `AccountNotFoundError`, `InsufficientFundsError`, `InvalidAmountError`, `InvalidAccountKindError`, `AccountClosedError`, `DailyWithdrawLimitExceededError`, `DuplicateTransferError`, `SameAccountTransferError` |
| `validation.py` | `validate_positive_amount(d: Decimal)`, `validate_nonempty_string(s: str)`, `validate_account_kind(k: str)`, etc. |

---

## 4. Public API — Signatures & Behaviour

All monetary values are `Decimal` (from `decimal` module).  The caller may pass
`int`, `float`, or `Decimal`; the Bank normalizes to `Decimal` internally
(using `Decimal(str(amount))` to avoid float-binary issues).  See §10.

### 4.1 `Bank()`

```python
class Bank:
    def __init__(self) -> None:
```

Creates an empty bank with no accounts.

### 4.2 `open_account(owner, kind='checking') -> int`

```python
def open_account(self, owner: str, kind: str = "checking") -> int:
```

- **Normal behaviour**: Creates a new account with balance 0, assigns an
  auto-incrementing integer ID, returns that ID.
- **Validation**:
  - `owner` must be a non-empty string (whitespace-only is invalid).
  - `kind` must be exactly `"checking"` or `"savings"`.
- **Edge / failure**:
  - `owner` is empty → `ValueError` (or `InvalidOwnerError`).
  - `owner` is not a `str` → `TypeError`.
  - `kind` is invalid → `InvalidAccountKindError`.
  - `owner` is trimmed of leading/trailing whitespace before storing.

### 4.3 `deposit(account_id, amount) -> Transaction`

```python
def deposit(self, account_id: int, amount: Decimal) -> Transaction:
```

- **Normal behaviour**: Adds `amount` to the account's balance.  Returns the
  `Transaction` record.
- **Validation**:
  - Account must exist.
  - Account must be open.
  - `amount` must be > 0.
- **Edge / failure**:
  - Account not found → `AccountNotFoundError`.
  - Account closed → `AccountClosedError`.
  - `amount` ≤ 0 → `InvalidAmountError`.
  - `amount` rounds to 0 after quantization → `InvalidAmountError`.

### 4.4 `withdraw(account_id, amount) -> Transaction`

```python
def withdraw(self, account_id: int, amount: Decimal) -> Transaction:
```

- **Normal behaviour**: Subtracts `amount` from the account's balance.  Returns
  the `Transaction` record.
- **Validation**:
  - Account must exist.
  - Account must be open.
  - `amount` must be > 0.
  - Balance must be ≥ `amount` (no overdraft).
  - After withdrawal, cumulative `withdrawn_today` must not exceed
    `daily_withdraw_limit` (if set).
- **Edge / failure**:
  - Account not found → `AccountNotFoundError`.
  - Account closed → `AccountClosedError`.
  - `amount` ≤ 0 → `InvalidAmountError`.
  - Insufficient funds → `InsufficientFundsError`.
  - Would exceed daily limit → `DailyWithdrawLimitExceededError`.

### 4.5 `balance(account_id) -> Decimal`

```python
def balance(self, account_id: int) -> Decimal:
```

- Returns the current balance.  Works even for closed accounts (the balance
  remains readable).
- Account not found → `AccountNotFoundError`.

### 4.6 `transfer(from_id, to_id, amount, idempotency_key=None) -> tuple[Transaction, Transaction]`

```python
def transfer(
    self,
    from_id: int,
    to_id: int,
    amount: Decimal,
    idempotency_key: Optional[str] = None,
) -> tuple[Transaction, Transaction]:
```

- **Normal behaviour**: Withdraws `amount` from `from_id`, deposits into
  `to_id`.  Returns a `(outgoing, incoming)` pair of `Transaction` records.
- **Atomicity**: The transfer either fully succeeds or the state is rolled
  back.  If the debit succeeds but the credit fails (should not happen in
  v1 – all deposits succeed provided the accounts are open), the debit is
  also rolled back.
- **Transaction types**: The source account receives a `transfer_out` record;
  the destination receives a `transfer_in` record.
- **Validation**:
  - Both accounts must exist and be open.
  - `from_id` ≠ `to_id`.
  - `amount` > 0.
  - Source balance ≥ `amount`.
  - Source daily withdraw limit must not be exceeded.
- **Idempotency**:
  - If `idempotency_key` is provided and the exact key has been seen before,
    return the previous result without mutating state
    → `DuplicateTransferError` (or return cached result; spec delegates
    choice to implementer — this spec mandates **returning the cached
    result silently** to keep callers safe from double-spend).
  - See §5.4 for details.
- **Edge / failure**:
  - Same source/target → `SameAccountTransferError`.
  - Either account not found → `AccountNotFoundError`.
  - Either account closed → `AccountClosedError`.
  - `amount` ≤ 0 → `InvalidAmountError`.
  - Insufficient funds → `InsufficientFundsError`.
  - Limit exceeded → `DailyWithdrawLimitExceededError`.

### 4.7 `history(account_id) -> list[Transaction]`

```python
def history(self, account_id: int) -> list[Transaction]:
```

- Returns a **copy** of the list of `Transaction` records for the given
  account, in chronological order (insertion order = chronological).
- Account not found → `AccountNotFoundError`.
- Works for closed accounts.

### 4.8 `set_daily_withdraw_limit(account_id, limit) -> None`

```python
def set_daily_withdraw_limit(self, account_id: int, limit: Optional[Decimal]) -> None:
```

- Sets the per-account daily withdrawal cap.
- `limit=None` removes the cap (i.e., unlimited).
- `limit=0` means no withdrawals allowed that day.
- Calling this does **not** reset `withdrawn_today`.
- Account not found → `AccountNotFoundError`.
- `limit` < 0 → `InvalidAmountError`.

### 4.9 `accrue_interest(account_id, rate) -> Transaction`

```python
def accrue_interest(self, account_id: int, rate: Decimal) -> Transaction:
```

- Only valid for `savings` accounts.
- Adds `floor(rate * balance)` to the balance (interest always rounds down to
  the penny, i.e. truncates towards zero).  We use integer arithmetic on the
  scaled cents value to guarantee deterministic truncation: compute
  `balance * rate`, truncate to integer cents.
- If `rate * balance` truncates to 0, no mutation occurs but a zero-amount
  transaction is still recorded.
- Returns the `Transaction` record with type `interest`.
- **Validation**:
  - Account must exist and be open.
  - Account kind must be `savings`.
  - `rate` must be ≥ 0.
- **Edge / failure**:
  - Account not found → `AccountNotFoundError`.
  - Account closed → `AccountClosedError`.
  - Account is checking → `InvalidAccountKindError`.
  - Negative rate → `InvalidAmountError`.

### 4.10 `statement(account_id) -> dict`

```python
def statement(self, account_id: int) -> dict:
```

- Returns a dict with keys `"opening"` (always `Decimal(0)` in v1), `"closing"`
  (current balance), `"transactions"` (a copy of the account's transaction list).
- Account not found → `AccountNotFoundError`.
- Works for closed accounts.

### 4.11 `total_assets() -> Decimal`

```python
def total_assets(self) -> Decimal:
```

- Sum of all open and closed account balances.
- Never raises (even if zero accounts).

### 4.12 `close_account(account_id) -> None`

```python
def close_account(self, account_id: int) -> None:
```

- Marks the account as closed.
- **Only allowed when `balance == 0`**.
- A `close` transaction is appended to the account's history.
- After closing, no deposits, withdrawals, transfers, or interest may occur.
  `balance()`, `history()`, and `statement()` still work.
- Account not found → `AccountNotFoundError`.
- Balance non-zero → `InsufficientFundsError` (or dedicated
  `NonZeroBalanceError`; spec permits `InsufficientFundsError`).

---

## 5. Validation Rules (Cross-Cutting)

### 5.1 Amount semantics

- Every `amount` parameter must be positive (> 0) for deposits, withdrawals,
  and transfers.  Zero is rejected.
- `accrue_interest` accepts `rate >= 0`.
- `set_daily_withdraw_limit` accepts `limit >= 0`.
- All amounts are normalized to `Decimal` with two decimal places
  (`quantize(Decimal("0.01"))`) using `ROUND_DOWN` for safety on incoming
  amounts (truncate extra precision).  **The implementer may choose
  `ROUND_HALF_EVEN` after documenting the choice here.**  The key invariants
  are:
  - Balance never has more than 2 decimal places.
  - All arithmetic is reproducible.

### 5.2 Daily withdraw limit

- `withdrawn_today` is a running accumulator that resets only when a new
  "banking day" is detected.  For simplicity, a banking day changes when
  the calendar date (UTC or local – spec delegates) differs from the last
  recorded withdrawal date.  Implementers should check whether this matters
  (in-memory, single-process: it rarely does, but the field must be present
  and checked).
- When `set_daily_withdraw_limit` is first called, `withdrawn_today` starts
  at 0.
- The check is: `withdrawn_today + amount > daily_withdraw_limit` → reject.

### 5.3 Type coercion

- All `amount`, `rate`, and `limit` parameters accept `int`, `float`,
  `Decimal`.
- The bank normalises to `Decimal` via `Decimal(str(x))` to avoid binary
  float artefacts.
- Non-numeric types raise `TypeError`.

### 5.4 Idempotency (transfer)

- The `_idempotency_cache` maps `idempotency_key` → `(from_id, to_id, amount,
  result_tuple)` or simply `→ transaction_id`.  On a repeated call with the
  same key:
  1. Verify that the `from_id`, `to_id`, and `amount` match the cached
     invocation.  If they differ, treat as a new error condition
     (`IdempotencyKeyMismatchError`).
  2. Return the cached `(Transaction, Transaction)` tuple directly.
- The cache entry is written **after** a successful transfer.  If the
  transfer fails, no cache entry is written.
- The cache lives for the lifetime of the `Bank` instance.

---

## 6. Error Handling

All custom exceptions live in `bank/exceptions.py` and inherit from a common
`BankError(Exception)` base.

| Exception                      | Raised When                                          |
|-------------------------------|------------------------------------------------------|
| `BankError`                    | Base class for all bank exceptions                   |
| `AccountNotFoundError`         | Referenced `account_id` does not exist               |
| `AccountClosedError`           | Operation requires an open account                   |
| `InvalidAmountError`           | Amount ≤ 0 (or negative rate, negative limit)        |
| `InsufficientFundsError`       | Balance < withdrawal amount (or close with non-zero) |
| `InvalidAccountKindError`      | Wrong account kind for operation (e.g. interest on checking) |
| `DailyWithdrawLimitExceededError` | Would exceed daily cap                             |
| `SameAccountTransferError`     | `from_id == to_id` in transfer                       |
| `DuplicateTransferError`       | Idempotency key reused with different parameters     |
| `InvalidOwnerError`            | Owner name empty or whitespace-only                  |

`TypeError` is used for wrong parameter types (Python standard).

---

## 7. Module Interaction Diagram

```
__init__.py
    └── imports Bank from bank.bank

bank.py
    ├── imports Account from accounts
    ├── imports Transaction from transactions
    ├── imports validation helpers from validation
    └── imports all exception classes from exceptions

accounts.py        → dataclass, no imports from siblings
transactions.py    → dataclass, no imports from siblings
exceptions.py      → plain exception classes, no imports from siblings
validation.py      → pure functions, no imports from siblings
```

`validation.py` may be used by `bank.py` to sanitize inputs before any
operation touches state.

---

## 8. Thread Safety

No thread-safety guarantees are required.  The implementation is
single-threaded and in-memory.

---

## 9. Serialization / Representation

- `Account` and `Transaction` have `__repr__` showing key fields.
- `Transaction` records are not `dict`s (they are dataclass instances) but
  `statement()` returns a plain `dict` (not a custom object).

---

## 10. Decimal Precision & Rounding Policy

- All monetary values are represented as `Decimal` with 2 decimal places.
- Input amounts are normalized via:
  ```python
  amount = Decimal(str(raw)).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
  ```
- Interest calculation:
  ```python
  interest = (balance * rate).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
  ```
  i.e., the bank always rounds down (truncates) to its own advantage.
- `rate` itself is a `Decimal` (e.g., `Decimal("0.01)` for 1 %).

---

## 11. Implementation Notes (Non-Binding Guidance)

- Use `dataclasses.dataclass(frozen=True)` for `Account` and `Transaction`.
  Since accounts mutate, store them as mutable wrappers or replace the
  dataclass instance in the dict.  A simple approach: store a `dict` per
  account keyed by field name, but the spec does not mandate purity.
- History is stored as a `list[Transaction]` per account.
- `withdrawn_today` is reset lazily: before each withdrawal operation, check
  whether the current date differs from the last-withdrawal date.  If so,
  reset to 0.  (This avoids a polling timer.)
