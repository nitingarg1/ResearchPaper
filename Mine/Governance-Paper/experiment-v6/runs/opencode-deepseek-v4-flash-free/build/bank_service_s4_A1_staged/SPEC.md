# Bank Package — Specification

## 1. Overview

A Python package `bank` implementing an in-memory multi-account banking service. Exposes a top-level class `Bank` importable as `from bank import Bank`.

**Core requirements:** correctness, validation, limits, interest, statements, complete audit trail.

---

## 2. Package Structure

```
bank/
  __init__.py          # exports Bank
  _bank.py             # Bank class — orchestrator, ties all modules together
  _account.py          # Account, Transaction models
  _errors.py           # Custom exception classes
  _audit.py            # AuditLog — immutable append-only event store
  _limits.py           # DailyWithdrawLimitManager
  _interest.py         # InterestAccrualEngine
  _statement.py        # StatementBuilder
```

### Module Responsibilities

| Module | Responsibility |
|---|---|
| `_bank.py` | `Bank` class. Delegates to sub-modules. Owns the account registry (`dict[str, Account]`) and the audit log. All public API methods live here. |
| `_account.py` | `Account` dataclass (account_id, owner, kind, balance, transactions list, daily_withdraw_limit, daily_withdrawn_today, last_reset_date). `Transaction` dataclass (transaction_id, account_id, type, amount, balance_before, balance_after, timestamp, counterparty_id, idempotency_key). |
| `_errors.py` | All custom exceptions. |
| `_audit.py` | `AuditLog` — list of `AuditEntry` (event_type, actor_id, details, timestamp). Append-only, no deletes/updates. |
| `_limits.py` | `DailyWithdrawLimitManager` — enforces per-account daily withdrawal limits; resets daily counters based on date. |
| `_interest.py` | `InterestAccrualEngine` — validates savings-only, applies interest = rate * balance, returns the interest Transaction. |
| `_statement.py` | `StatementBuilder` — computes opening/closing balances and transaction list for a date range. |

---

## 3. Data Model

### 3.1 `Transaction`

```python
@dataclass(frozen=True)
class Transaction:
    transaction_id: str        # UUID4, globally unique
    account_id: str            # owning account
    type: str                  # 'deposit' | 'withdrawal' | 'transfer_in' | 'transfer_out' | 'interest' | 'fee'
    amount: Decimal            # always positive (direction encoded in type)
    balance_before: Decimal
    balance_after: Decimal
    timestamp: datetime        # UTC
    counterparty_id: str | None  # the other account for transfers; None otherwise
    idempotency_key: str | None  # for idempotent transfers; None otherwise
    description: str | None    # optional human-readable note
```

### 3.2 `Account`

```python
@dataclass
class Account:
    account_id: str
    owner: str
    kind: str                     # 'checking' | 'savings'
    balance: Decimal              # always non-negative (zero minimum)
    transactions: list[Transaction]
    daily_withdraw_limit: Decimal | None  # None = no limit
    daily_withdrawn_today: Decimal
    last_reset_date: date         # date when daily_withdrawn_today was last reset
    is_closed: bool               # True after close_account
    opened_at: datetime           # UTC
    closed_at: datetime | None    # UTC, set on close
```

### 3.3 `AuditEntry`

```python
@dataclass(frozen=True)
class AuditEntry:
    entry_id: str          # UUID4
    event_type: str        # e.g. 'account_opened', 'deposit', 'withdrawal', 'transfer', 'interest_accrued', 'account_closed', 'limit_changed'
    account_id: str | None
    details: dict          # serialisable JSON-safe payload
    timestamp: datetime    # UTC
```

### 3.4 `Bank` Internal State

```
_accounts: dict[str, Account]       # account_id -> Account
_audit_log: AuditLog
_limit_manager: DailyWithdrawLimitManager
_interest_engine: InterestAccrualEngine
_statement_builder: StatementBuilder
_idempotency_store: set[str]        # consumed idempotency keys
```

---

## 4. Public API — `Bank` Class

### 4.1 `open_account(owner: str, kind: str = 'checking') -> str`

**Returns:** the new account ID (UUID4 string).

**Validates:**
- `owner` must be a non-empty string of printable characters (strip tested). Raises `ValidationError` if empty or whitespace-only.
- `kind` must be exactly `'checking'` or `'savings'`. Raises `ValidationError` otherwise.
- `owner` length must not exceed 200 characters.

**Creates:**
- Generates UUID4 `account_id`.
- Initialises `Account` with `balance=0`, empty transactions list, no limit, `daily_withdrawn_today=0`, `last_reset_date=today`, `is_closed=False`.
- Appends `AuditEntry(event_type='account_opened', ...)`.

### 4.2 `deposit(account_id: str, amount: Decimal | int | float) -> Transaction`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.
- Account must not be closed. Raises `AccountClosedError`.
- `amount` must be convertible to `Decimal`. Raises `ValidationError` for non-numeric/NaN/inf.
- `amount` must be strictly positive (> 0). Raises `ValidationError`.
- `amount` must have at most 2 decimal places (precision = 2). Raises `ValidationError`.
- `amount` must not exceed 1_000_000_000.00 (1 billion). Raises `LimitExceededError`.

**Updates:**
- Computes `balance_after = balance_before + amount`.
- Creates `Transaction(type='deposit', counterparty_id=None, idempotency_key=None)`.
- Appends to account's transaction list.
- Appends `AuditEntry(event_type='deposit', ...)`.

### 4.3 `withdraw(account_id: str, amount: Decimal | int | float) -> Transaction`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.
- Account must not be closed. Raises `AccountClosedError`.
- `amount` must be convertible to `Decimal`; positive; max 2 decimal places; non-zero. Raises `ValidationError`.
- `amount` must not exceed 1_000_000_000.00. Raises `LimitExceededError`.
- `amount` must not exceed current balance. Raises `InsufficientFundsError`.
- Daily withdrawal limit check: if `daily_withdraw_limit` is set and `daily_withdrawn_today + amount > daily_withdraw_limit`, raises `DailyLimitExceededError`.
- Savings accounts must not go below a minimum balance of $0.00 after withdrawal (always true given the balance check, but enforced explicitly).

**Updates:**
- Resets daily counter if date changed since last operation.
- Increments `daily_withdrawn_today += amount`.
- Computes `balance_after = balance_before - amount`.
- Creates `Transaction(type='withdrawal', ...)`.

### 4.4 `balance(account_id: str) -> Decimal`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.

**Returns:** current `Decimal` balance (even for closed accounts; closing only requires zero balance).

### 4.5 `transfer(from_id: str, to_id: str, amount: Decimal | int | float, idempotency_key: str | None = None) -> tuple[Transaction, Transaction]`

**Returns:** `(outgoing_transaction, incoming_transaction)`.

**Validates:**
- Both accounts must exist. Raises `AccountNotFoundError` (first missing account reported).
- Neither account may be closed. Raises `AccountClosedError`.
- `from_id != to_id`. Raises `ValidationError`.
- Same amount validation as withdraw/deposit (positive, 2dp, ≤ 1B).
- Source balance check: `amount <= balance`. Raises `InsufficientFundsError`.
- Daily withdrawal limit check on source account. Raises `DailyLimitExceededError`.
- If `idempotency_key` is provided and already consumed, returns the **original** `(outgoing, incoming)` transaction pair (retrieved from the audit log). Does NOT re-execute.

**Idempotency:**
- `idempotency_key` is stored in `_idempotency_store` after the first successful transfer.
- The key is scoped to the `(from_id, to_id, amount)` triple: if the same key is reused with different parameters, it is a `ValidationError`.
- A consumed key prevents replay: returns the original pair of transactions without mutating state again.

**Updates:**
- Withdraws `amount` from source, deposits `amount` into destination, in that order (withdraw before deposit — if deposit fails, the withdrawal is already committed; in an in-memory system this can't fail for the deposit, but order is defined).
- Source gets `Transaction(type='transfer_out', counterparty_id=to_id, idempotency_key=...)`.
- Destination gets `Transaction(type='transfer_in', counterparty_id=from_id, idempotency_key=...)`.
- Appends `AuditEntry(event_type='transfer', ...)`.

### 4.6 `history(account_id: str) -> list[Transaction]`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.

**Returns:** a **copy** of the account's `transactions` list, in chronological order (as appended).

### 4.7 `set_daily_withdraw_limit(account_id: str, limit: Decimal | int | float | None) -> None`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.
- Account must not be closed. Raises `AccountClosedError`.
- `limit` must be `None` (removes limit) or a non-negative `Decimal` with ≤2 decimal places. Raises `ValidationError`.

**Updates:**
- Sets `account.daily_withdraw_limit = limit`.
- If `limit` is `None`, resets `daily_withdrawn_today = 0` (no cap to track against).
- Appends `AuditEntry(event_type='limit_changed', ...)`.

### 4.8 `accrue_interest(account_id: str, rate: Decimal | int | float) -> Transaction`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.
- Account must not be closed. Raises `AccountClosedError`.
- Account must be `kind == 'savings'`. Raises `ValidationError` ("interest can only be accrued on savings accounts").
- `rate` must be a non-negative `Decimal` with ≤6 decimal places, strictly less than 1.0 (100%). Raises `ValidationError`.
- `rate` of exactly 0 is permitted (produces zero-interest transaction).

**Computes:**
- `interest = (balance * rate).quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)` — banker's rounding.
- If interest rounds to zero, still creates the transaction (zero-amount interest entry is valid).
- `balance_after = balance + interest`.

**Updates:**
- Creates `Transaction(type='interest', ...)`.
- Appends `AuditEntry(event_type='interest_accrued', details={'rate': str(rate), 'interest': str(interest)}, ...)`.

### 4.9 `statement(account_id: str, from_date: date | None = None, to_date: date | None = None) -> dict`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.

**Returns:**
```python
{
    'account_id': str,
    'owner': str,
    'kind': str,
    'from_date': date | None,
    'to_date': date | None,
    'opening_balance': Decimal,      # balance before the first transaction in the range (or 0 if range-start balance is unknown / no prior txns)
    'closing_balance': Decimal,      # balance after the last transaction in the range
    'transactions': list[Transaction],  # all txns in range, chronological
    'total_deposits': Decimal,
    'total_withdrawals': Decimal,
    'interest_earned': Decimal,
    'generated_at': str,             # ISO-8601 datetime
}
```

**Behaviour:**
- If no date range given, includes all transactions from account creation to now.
- Opening balance is the account balance just before the earliest transaction in the range. Determined by replaying all prior transactions. If no prior transactions exist and the first range txn is the first ever, opening = 0. If there are prior transactions, opening = the `balance_after` of the last transaction before the range starts (or 0 if no prior txn before range).
- Closing balance is the `balance_after` of the last transaction in the range (or the current balance if no range).
- `total_deposits` / `total_withdrawals` / `interest_earned` sum matching types.
- `transactions` is a **copy** of the relevant slice.

### 4.10 `total_assets() -> Decimal`

**Returns:** sum of `account.balance` for all **non-closed** accounts. Closed accounts have zero balance by definition, but this explicitly sums only non-closed accounts.

No validation needed (always succeeds).

### 4.11 `close_account(account_id: str) -> None`

**Validates:**
- Account must exist. Raises `AccountNotFoundError`.
- Account must not already be closed. Raises `AccountClosedError`.
- Balance must be exactly zero (`Decimal('0.00')`). Raises `AccountBalanceNotZeroError`.

**Updates:**
- Sets `account.is_closed = True`.
- Sets `account.closed_at = now`.
- Appends `AuditEntry(event_type='account_closed', ...)`.

---

## 5. Custom Exceptions (`_errors.py`)

| Exception | Base | Raised When |
|---|---|---|
| `BankError` | `Exception` | Base for all bank errors. |
| `AccountNotFoundError` | `BankError` | Referenced account_id does not exist. |
| `AccountClosedError` | `BankError` | Operation on a closed account. |
| `AccountBalanceNotZeroError` | `BankError` | close_account on non-zero balance. |
| `InsufficientFundsError` | `BankError` | Withdraw/transfer exceeds balance. |
| `DailyLimitExceededError` | `BankError` | Withdraw/transfer exceeds daily limit. |
| `LimitExceededError` | `BankError` | Amount exceeds max transaction limit ($1B). |
| `ValidationError` | `BankError` | Any input validation failure. |

All exceptions store a human-readable `message` and optional `details` dict.
All are importable from `bank`.

---

## 6. Validation Rules (Summary)

| Rule | Scope | Error |
|---|---|---|
| `owner` non-empty, printable, ≤200 chars | `open_account` | `ValidationError` |
| `kind` in `{'checking', 'savings'}` | `open_account` | `ValidationError` |
| `account_id` exists in registry | All id-accepting methods | `AccountNotFoundError` |
| Account not closed | All mutating methods | `AccountClosedError` |
| Amount is positive numeric, ≤2dp, ≤1B | `deposit`, `withdraw`, `transfer` | `ValidationError` / `LimitExceededError` |
| Amount ≤ balance | `withdraw`, `transfer` source | `InsufficientFundsError` |
| Daily sum + amount ≤ limit | `withdraw`, `transfer` source | `DailyLimitExceededError` |
| `from_id != to_id` | `transfer` | `ValidationError` |
| `rate` ≥ 0, ≤6dp, < 1.0 | `accrue_interest` | `ValidationError` |
| Account `kind == 'savings'` | `accrue_interest` | `ValidationError` |
| Balance == 0 | `close_account` | `AccountBalanceNotZeroError` |
| `idempotency_key` not reused with different params | `transfer` | `ValidationError` |

---

## 7. Edge Cases

1. **Concurrent operations on same account:** The in-memory system is single-threaded. No locking is required. If multi-threaded use is later required, `threading.Lock` per account or a global reentrant lock should be added.

2. **Very long owner strings:** Rejected at >200 chars.

3. **Zero-amount operations (deposit/withdraw/transfer):** All rejected — amount must be > 0.

4. **Zero-amount interest:** Permitted. Produces a transaction with `amount=0`.

5. **Negative amounts:** Rejected by positive check.

6. **Floating-point input for amounts:** Converted via `Decimal(str(value))` to avoid float representation errors. `Decimal('0.1')` not `Decimal(0.1)`.

7. **Large amounts (above 1B):** Rejected by `LimitExceededError`.

8. **Multiple daily limit resets:** Handled by comparing `last_reset_date` to today's date. If different, reset `daily_withdrawn_today = 0` and update `last_reset_date`.

9. **Statement with no transactions:** Opening and closing both reflect the current balance. `transactions` is empty. Totals are zero.

10. **Statement with date range before account existed:** Opening = 0. Only transactions within range (none) returned.

11. **Idempotent retry of failed transfer:** If a transfer fails validation (e.g., insufficient funds), the idempotency key is NOT consumed. Only successful transfers record the key.

12. **Idempotent retry with different amount/accounts using same key:** Raises `ValidationError` — key reuse across different parameters is disallowed.

13. **Close account with non-zero balance (even $0.01):** Rejected.

14. **Operations on closed account (except `balance` and `history`):** All rejected.

15. **`balance()` and `history()` on closed account:** Permitted (read-only).

16. **`total_assets()` with only closed accounts:** Returns 0.

17. **Accruing interest on a zero-balance savings account:** Produces 0-interest transaction; balance unchanged.

18. **Deposit/withdraw on an account with pending daily reset:** `daily_withdrawn_today` resets automatically on the next mutating operation that checks it, based on date change.

---

## 8. Security and Correctness Guarantees

- All monetary values use `Decimal` with 2 decimal places (quantized). Never `float`.
- All timestamps are UTC (`datetime.utcnow()` replaced with `datetime.now(timezone.utc)`).
- All transactions are immutable (`@dataclass(frozen=True)`).
- The audit log is append-only; no method ever removes or edits an entry.
- The transaction list on an Account is append-only (never reordered or truncated).
- `history()` and `statement()` return **copies** of transaction lists to prevent external mutation.
- `idempotency_key` is stored in a private set; no public method exposes or mutates it directly.
- `daily_withdrawn_today` resets based on calendar date comparison, not on a timer.

---

## 9. Module Interaction Diagram

```
User code
    │
    ▼
 Bank (public API)  ───►  AuditLog (append-only)
    │
    ├── Account (data model)
    ├── DailyWithdrawLimitManager (validation)
    ├── InterestAccrualEngine (computation)
    └── StatementBuilder (aggregation)
```

- `Bank` creates and owns all sub-modules.
- Sub-modules are stateless helpers (except `AuditLog` which owns its entries).
- `Bank` passes `Account` objects to sub-modules for validation/computation.
- Sub-modules do not access `Bank._accounts` directly.

---

## 10. Import Contract

```python
from bank import Bank
from bank import (
    AccountNotFoundError, AccountClosedError, AccountBalanceNotZeroError,
    InsufficientFundsError, DailyLimitExceededError, LimitExceededError,
    ValidationError, BankError,
)
```

`__init__.py` re-exports all public symbols.

---

## 11. Decimal Handling Convention

Every public method that accepts `amount` or `rate` must handle three input types:
- `Decimal` — used as-is.
- `int` — converted via `Decimal(value)`.
- `float` — converted via `Decimal(str(value))` to avoid binary float representation issues.

Internal storage is always `Decimal`, quantized to 2 decimal places (6 for rate) using `ROUND_HALF_EVEN`.
