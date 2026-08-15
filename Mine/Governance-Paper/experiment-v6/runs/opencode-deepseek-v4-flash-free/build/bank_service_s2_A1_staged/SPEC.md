# Bank Package — Specification

## 1. Package Structure

```
bank/
  __init__.py          # exports Bank class
  models.py            # data classes / records
  errors.py            # custom exception hierarchy
  engine.py            # core state machine (accounts, balances)
  validation.py        # input validation helpers
  interest.py          # interest accrual logic
  statements.py        # statement generation
  audit.py             # audit trail (immutable transaction log)
  limits.py            # daily withdrawal limits
  transfers.py         # transfer logic with idempotency
  close.py             # account closure logic
```

Every layer calls downward into `engine.py` and `audit.py`. No layer skips another that it depends on.

---

## 2. Data Model (`models.py`)

### Account
| Field             | Type      | Description |
|-------------------|-----------|-------------|
| `account_id`      | `int`     | Auto-incremented, never reused |
| `owner`           | `str`     | Non-empty, trimmed |
| `kind`            | `str`     | `"checking"` or `"savings"` |
| `balance`         | `Decimal` | Always 2-decimal rounded, never negative |
| `is_open`         | `bool`    | `True` until `close_account` succeeds |
| `daily_withdraw_limit` | `Decimal \| None` | `None` means unlimited |
| `opened_at`       | `datetime`| UTC timestamp of account creation |

### TransactionRecord
| Field            | Type      | Description |
|------------------|-----------|-------------|
| `txn_id`         | `int`     | Auto-incremented, globally unique |
| `account_id`     | `int`     | Account this record belongs to |
| `kind`           | `str`     | `"deposit"`, `"withdrawal"`, `"transfer_out"`, `"transfer_in"`, `"interest"`, `"fee"`, `"closure"` |
| `amount`         | `Decimal` | Signed: positive for inflow, negative for outflow |
| `balance_after`  | `Decimal` | Balance on the account immediately after this txn |
| `timestamp`      | `datetime`| UTC timestamp |
| `description`    | `str`     | Human-readable (e.g., `"Transfer to account #2"`) |
| `idempotency_key`| `str \| None` | Only present on transfers |

### IdempotencyRecord
| Field             | Type      |
|-------------------|-----------|
| `idempotency_key` | `str`     |
| `from_id`         | `int`     |
| `to_id`           | `int`     |
| `amount`          | `Decimal` |
| `result`          | (see transfer flow) |

---

## 3. Error Hierarchy (`errors.py`)

```
BankError (Exception)
  AccountNotFoundError      # account_id does not exist
  AccountClosedError        # operation on closed account
  InsufficientFundsError    # balance < amount for withdrawal/transfer
  InvalidAmountError        # amount <= 0 or has >2 decimal places
  UnsupportedOperationError # e.g. accrue_interest on checking
  DailyLimitExceededError   # would exceed daily withdrawal limit
  TransferToSelfError       # from_id == to_id
  DuplicateIdempotencyError # idempotency_key already used (returns prior result)
  NegativeBalanceError      # operation would cause balance < 0
  AccountNotEmptyError      # close_account with non-zero balance
  InvalidOwnerError         # owner name is empty or whitespace-only
  InvalidAccountKindError   # kind not in {'checking', 'savings'}
```

Every public method either succeeds or raises one of these. No `AssertionError`, no `ValueError`, no generic `Exception` escapes.

---

## 4. Validation Rules (`validation.py`)

1. **owner**: Must be a non-empty string; stripped of leading/trailing whitespace before use.
2. **amount**: Must be a positive `Decimal` (or `int`/`float` that can be precisely converted to `Decimal`). Must have at most 2 decimal places. If `amount <= 0`, raise `InvalidAmountError`.
3. **account_id**: Must be an `int` referencing an existing, open account. If not found, raise `AccountNotFoundError`. If found but closed, raise `AccountClosedError`.
4. **kind**: Must be exactly `"checking"` or `"savings"` (case-sensitive). Raise `InvalidAccountKindError` otherwise.
5. **rate** (for `accrue_interest`): Must be a non-negative `Decimal` (or convertible). If negative, raise `InvalidAmountError`.

All monetary values are `Decimal` with `ROUND_HALF_EVEN` and 2 decimal places throughout.

---

## 5. Core Engine (`engine.py`)

Internal state:
- `_accounts`: `dict[int, Account]` — all accounts ever created (keyed by account_id)
- `_next_account_id`: `int` — monotonic counter, starts at 1
- `_daily_withdraw_tracker`: `dict[int, dict[str, Decimal]]` — account_id → date string → accumulated withdrawal amount

### `open_account(owner: str, kind: str) -> int`
1. Normalise owner via `validation.py`.
2. Validate owner, kind.
3. Create `Account` with balance=0, is_open=True, idempotency_key=None.
4. Assign `_next_account_id`, increment counter.
5. Append initial audit entry:
   - kind = `"deposit"`, amount = 0, balance_after = 0, description = `"Account opened"`
6. Return new account_id.

### `deposit(account_id: int, amount: Decimal) -> Decimal`
1. Validate account exists and is open.
2. Validate amount > 0.
3. Increase balance.
4. Append audit entry (kind = `"deposit"`, positive amount).
5. Return new balance.

### `withdraw(account_id: int, amount: Decimal) -> Decimal`
1. Validate account exists and is open.
2. Validate amount > 0.
3. If amount > balance, raise `InsufficientFundsError`.
4. Check daily withdrawal limit; if exceeded, raise `DailyLimitExceededError`.
5. Decrease balance.
6. Append audit entry (kind = `"withdrawal"`, negative amount).
7. Return new balance.

### `balance(account_id: int) -> Decimal`
1. Validate account exists (may be closed — returns final balance).
2. Return `account.balance`.

### `total_assets() -> Decimal`
1. Sum `balance` of every account where `is_open == True`.
2. Return as `Decimal`.

---

## 6. Audit Trail (`audit.py`)

Internal state:
- `_records`: `dict[int, list[TransactionRecord]]` — account_id → ordered list
- `_all_records`: `list[TransactionRecord]` — global insertion order
- `_next_txn_id`: `int` — monotonic, starts at 1

### `append(account, kind, amount, balance_after, description, idempotency_key=None) -> TransactionRecord`
1. Build `TransactionRecord` with `_next_txn_id`.
2. Append to `_records[account_id]` and `_all_records`.
3. Increment `_next_txn_id`.
4. Return record.

### `history(account_id: int) -> list[TransactionRecord]`
1. Validate account exists (open or closed).
2. Return shallow copy of `_records[account_id]`.

No records are ever mutated or deleted. This is an append-only log.

---

## 7. Daily Withdrawal Limits (`limits.py`)

Internal state: uses `engine._daily_withdraw_tracker`.

### `set_daily_withdraw_limit(account_id: int, limit: Decimal) -> None`
1. Validate account exists and is open.
2. Validate limit > 0 (or `None` to remove limit).
3. Store limit on `Account.daily_withdraw_limit`.

### `check_daily_limit(account_id: int, amount: Decimal) -> None` (internal)
1. If `account.daily_withdraw_limit is None`, allow.
2. Get today's date as `YYYY-MM-DD` string (UTC).
3. Compute `today_so_far = _daily_withdraw_tracker[account_id].get(today, 0)`.
4. If `today_so_far + amount > account.daily_withdraw_limit`, raise `DailyLimitExceededError`.

### `record_withdrawal(account_id: int, amount: Decimal) -> None` (internal)
1. Get today's date (UTC) as `YYYY-MM-DD`.
2. `_daily_withdraw_tracker[account_id][today] += amount`.

The engine calls `check_daily_limit` before `withdraw` and `record_withdrawal` after.

Daily tracking resets each UTC day naturally (new date key starts at 0).

---

## 8. Interest (`interest.py`)

### `accrue_interest(account_id: int, rate: Decimal) -> Decimal`
1. Validate account exists and is open.
2. Validate `account.kind == "savings"` — else raise `UnsupportedOperationError`.
3. Validate `rate >= 0` — else raise `InvalidAmountError`.
4. Compute `interest = (account.balance * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)`.
5. If `interest <= 0`, return `Decimal("0.00")` (no-op, no audit entry).
6. Increase account balance by interest.
7. Append audit entry (kind = `"interest"`, positive amount).
8. Return interest amount.

---

## 9. Statements (`statements.py`)

### `statement(account_id: int) -> dict`
1. Validate account exists (open or closed).
2. Retrieve `history(account_id)`.
3. If history is empty (should not happen for any account that exists):
   - `opening = Decimal("0.00")`
4. Else:
   - `opening = first_record.balance_after - first_record.amount`
     For the first entry which is the "Account opened" record, amount=0 so opening=0.
5. Return:
   ```python
   {
     "opening": Decimal,
     "closing": last_balance,
     "transactions": list[TransactionRecord]  # same objects as history
   }
   ```

---

## 10. Transfers (`transfers.py`)

Internal state:
- `_idempotency_store`: `dict[str, IdempotencyRecord]`

### `transfer(from_id: int, to_id: int, amount: Decimal, idempotency_key: str | None = None) -> None`
1. If `from_id == to_id`, raise `TransferToSelfError`.
2. Validate both accounts exist and are open.
3. Validate amount > 0.
4. **Idempotency check**:
   - If `idempotency_key is not None` and key exists in store:
     - Retrieve `IdempotencyRecord`.
     - If `(from_id, to_id, amount)` match, **return `None` silently** (it already happened).
     - If mismatch, raise `DuplicateIdempotencyError`.
5. Check `from` balance >= amount — else `InsufficientFundsError`.
6. Check daily withdrawal limit on `from` account.
7. **Execute atomically** (both-or-neither):
   a. Debit `from` balance.
   b. Credit `to` balance.
   c. Append audit entry to `from`:
      - kind = `"transfer_out"`, negative amount, description = `"Transfer to account #{to_id}"`
   d. Append audit entry to `to`:
      - kind = `"transfer_in"`, positive amount, description = `"Transfer from account #{from_id}"`
   e. Record withdrawal in daily tracker.
   f. If `idempotency_key` given, store `IdempotencyRecord(...)`.
8. Return `None`.

The atomicity guarantee is in-memory with no locking; single-threaded assumption is fine for this spec.

---

## 11. Account Closure (`close.py`)

### `close_account(account_id: int) -> None`
1. Validate account exists.
2. Validate `account.is_open == True` — else raise `AccountClosedError`.
3. Validate `account.balance == 0` — else raise `AccountNotEmptyError`.
4. Set `account.is_open = False`.
5. Append audit entry:
   - kind = `"closure"`, amount = 0, balance_after = 0, description = `"Account closed"`
6. Return `None`.

Closed accounts:
- Cannot be deposited into, withdrawn from, transferred to/from, or have interest accrued.
- Can be queried via `balance()` (returns final balance), `history()`.
- Can have `statement()` generated.

---

## 12. Public Facade — `Bank` class (`__init__.py`)

```python
from bank import Bank
```

The `Bank` class composes all modules:

```python
class Bank:
    def __init__(self):
        self._engine = Engine()
        self._audit = Audit()
        self._limits = Limits(self._engine, self._audit)
        self._interest = Interest(self._engine, self._audit)
        self._transfers = Transfers(self._engine, self._audit, self._limits)
        self._close = Close(self._engine, self._audit)
        self._statements = Statements(self._engine, self._audit)

    def open_account(self, owner, kind='checking') -> int: ...
    def deposit(self, account_id, amount) -> Decimal: ...
    def withdraw(self, account_id, amount) -> Decimal: ...
    def balance(self, account_id) -> Decimal: ...
    def close_account(self, account_id) -> None: ...
    def transfer(self, from_id, to_id, amount, idempotency_key=None) -> None: ...
    def accrue_interest(self, account_id, rate) -> Decimal: ...
    def set_daily_withdraw_limit(self, account_id, limit) -> None: ...
    def history(self, account_id) -> list: ...
    def statement(self, account_id) -> dict: ...
    def total_assets(self) -> Decimal: ...
```

Each delegates to the appropriate sub-module after validation.

---

## 13. Edge Cases and Failure Modes (Complete Catalog)

| Scenario | Behaviour |
|---|---|
| Deposit 0 or negative amount | `InvalidAmountError` |
| Withdraw 0 or negative amount | `InvalidAmountError` |
| Withdraw > balance | `InsufficientFundsError` before limit check |
| Transfer 0 or negative amount | `InvalidAmountError` |
| Transfer > from balance | `InsufficientFundsError` |
| Transfer to same account | `TransferToSelfError` |
| Deposit into closed account | `AccountClosedError` |
| Withdraw from closed account | `AccountClosedError` |
| Transfer involving closed account (either side) | `AccountClosedError` |
| Accrue interest on checking account | `UnsupportedOperationError` |
| Accrue interest on closed account | `AccountClosedError` |
| Accrue interest with negative rate | `InvalidAmountError` |
| Accrue interest with zero/positive rate on zero balance | No-op, returns `Decimal("0.00")` |
| Close account with non-zero balance | `AccountNotEmptyError` |
| Close already-closed account | `AccountClosedError` |
| Daily withdrawal limit hit | `DailyLimitExceededError` |
| Set daily limit to 0 or negative | `InvalidAmountError` |
| Set daily limit to `None` | Removes limit (allowed) |
| Transfer with duplicate idempotency key, same params | Silent no-op, returns `None` |
| Transfer with duplicate idempotency key, different params | `DuplicateIdempotencyError` |
| Transfer with idempotency_key=None | Always executes (no dedup) |
| Open account with empty owner | `InvalidOwnerError` |
| Open account with invalid kind | `InvalidAccountKindError` |
| Open account with trailing spaces in owner | Owner is stripped; succeeds |
| `balance()` on non-existent account | `AccountNotFoundError` |
| `balance()` on closed account | Returns final balance (allowed) |
| `history()` on non-existent account | `AccountNotFoundError` |
| `history()` on closed account | Returns full history (allowed) |
| `statement()` on non-existent account | `AccountNotFoundError` |
| `statement()` on closed account | Returns statement with closing=0 (allowed) |
| `total_assets()` | Only counts open accounts |
| `amount` passed as `float` | Converted to `Decimal`; must not have >2 fraction digits after conversion |

---

## 14. Module Dependency Graph

```
  __init__.py
      │
      ├──> engine.py     (no deps on other bank modules)
      ├──> audit.py      (no deps)
      ├──> validation.py (no deps)
      ├──> limits.py     (depends: engine, audit)
      ├──> interest.py   (depends: engine, audit)
      ├──> transfers.py  (depends: engine, audit, limits)
      ├──> close.py      (depends: engine, audit)
      └──> statements.py (depends: engine, audit)

  models.py and errors.py are imported by all modules that need them.
```

---

## 15. Concurrency Model

This implementation is single-threaded. No locks, no threading primitives. If concurrency is added later, all balance mutations and the idempotency store must be protected by a single `threading.Lock` in `engine.py` (or use `threading.RLock` for nested operations like `transfer`).

---

## 16. Decimal Handling

- All monetary values use `decimal.Decimal`.
- Construction from `int` or `str` is preferred; `float` is accepted but immediately converted via `Decimal(repr(f))`.
- Quantization: `amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)` on every store operation.
- Comparison uses `Decimal` comparison semantics throughout.
