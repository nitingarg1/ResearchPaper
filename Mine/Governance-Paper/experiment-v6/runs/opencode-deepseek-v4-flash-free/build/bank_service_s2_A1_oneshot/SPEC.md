# Bank — In-Memory Multi-Account Banking Service

## Overview

A Python package that models a real financial system: every account, every
transaction, every validation rule, every audit record.  All monetary values
use `decimal.Decimal` with two‑decimal‑place precision.  No data is persisted
to disk — the `Bank` object holds everything in memory.

---

## Module Architecture

```
bank/
  __init__.py      # Public entry point; exports Bank
  _exceptions.py   # Hierarchical exception classes
  _transaction.py  # Transaction (frozen dataclass)
  _account.py      # Account (dataclass with mutable fields)
  _bank.py         # Bank — the top‑level service class
```

`from bank import Bank` is the only supported import.  Everything prefixed
with `_` is internal.

---

## Data Model

### `Account` (internal, `_account.py`)

| Field | Type | Default | Description |
|---|---|---|---|
| `account_id` | `str` | (required) | UUID4, assigned on creation |
| `owner` | `str` | (required) | Human name or identifier |
| `kind` | `str` | (required) | `"checking"` or `"savings"` |
| `balance` | `Decimal` | `Decimal('0')` | Current balance, always ≥ 0 |
| `daily_withdraw_limit` | `Decimal \| None` | `None` | Upper bound for a single day’s withdrawals + transfers‑out; `None` = unlimited |
| `withdrawn_today` | `Decimal` | `Decimal('0')` | Cumulative amount withdrawn today (resets on day change) |
| `last_withdraw_reset_date` | `date \| None` | `None` | Date of the most recent reset of `withdrawn_today` |
| `is_open` | `bool` | `True` | `False` after `close_account` |
| `created_at` | `datetime` | `datetime.now()` | Timestamp of account creation |
| `closed_at` | `datetime \| None` | `None` | Timestamp of closure |

**Invariants:**
- `balance >= 0` at all times.
- `kind ∈ {'checking', 'savings'}`.
- `withdrawn_today <= daily_withdraw_limit` when a limit is set.
- `is_open == True` to perform any mutating operation.
- `balance == 0` is required before `is_open` can be set to `False`.

### `Transaction` (internal, `_transaction.py` — frozen dataclass)

| Field | Type | Default | Description |
|---|---|---|---|
| `transaction_id` | `str` | (required) | UUID4, assigned on creation |
| `account_id` | `str` | (required) | The affected account |
| `type` | `str` | (required) | One of the 7 transaction types below |
| `amount` | `Decimal` | (required) | Always positive in the record |
| `timestamp` | `datetime` | (required) | When the operation occurred |
| `description` | `str` | `""` | Human‑readable summary |
| `related_account_id` | `str \| None` | `None` | Counterpart account for transfers |
| `idempotency_key` | `str \| None` | `None` | Idempotency key for transfers |

**Transaction types (`type`):**

| Type | Meaning |
|---|---|
| `deposit` | Cash added |
| `withdrawal` | Cash removed |
| `transfer_out` | Outgoing leg of a transfer (from‑side) |
| `transfer_in` | Incoming leg of a transfer (to‑side) |
| `interest` | Interest credited |
| `fee` | Fee debited |
| `closure` | Account closed |

### Idempotency Record (internal, `_bank.py`)

```python
_idempotency: dict[str, tuple[str, str, Decimal]]
# key -> (from_account_id, to_account_id, amount)
```

Used to detect and reject replayed `transfer()` calls.

---

## Public API — `Bank` class

All amounts are `Decimal` or coercible to `Decimal`.  Methods raise
`BankError` subclasses on failure; no method returns `None` on error.

### `open_account(owner: str, kind: str = 'checking') -> str`

Create a new account.

| Condition | Behaviour |
|---|---|
| `owner` is empty or whitespace‑only | `ValueError` |
| `kind` not in `{'checking', 'savings'}` | `InvalidAccountKindError` |
| Success | Returns the new `account_id` (UUID4 string) |

No initial deposit is made.  The account balance starts at 0.

### `deposit(account_id: str, amount: Decimal) -> None`

Add funds to an open account.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Account is closed | `AccountClosedError` |
| `amount <= 0` | `InvalidAmountError` |
| Success | Adds `amount` to `balance`; records a `deposit` transaction |

### `withdraw(account_id: str, amount: Decimal) -> None`

Remove funds from an open account.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Account is closed | `AccountClosedError` |
| `amount <= 0` | `InvalidAmountError` |
| `balance < amount` | `InsufficientFundsError` |
| Daily withdraw limit would be exceeded | `DailyWithdrawLimitExceededError` |
| Success | Subtracts `amount` from `balance`; records a `withdrawal` transaction; updates `withdrawn_today` |

### `balance(account_id: str) -> Decimal`

Return the current balance.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Account exists (open or closed) | Returns `balance` |

### `transfer(from_id: str, to_id: str, amount: Decimal, idempotency_key: str | None = None) -> None`

Move funds between two open accounts atomically.

| Condition | Behaviour |
|---|---|
| Either account does not exist | `AccountNotFoundError` |
| Either account is closed | `AccountClosedError` |
| `from_id == to_id` | `TransferToSameAccountError` |
| `amount <= 0` | `InvalidAmountError` |
| Source balance < amount | `InsufficientFundsError` |
| Source daily limit would be exceeded | `DailyWithdrawLimitExceededError` |
| `idempotency_key` provided **and** previously used with **different** params | `IdempotencyKeyMismatchError` |
| `idempotency_key` provided **and** previously used with **same** params | Silent no‑op (idempotent replay) |
| Success | Records `transfer_out` on source, `transfer_in` on destination |

The daily‑withdraw‑limit check applies to the source account only.

### `history(account_id: str) -> list[Transaction]`

Return every transaction for the given account, in chronological order.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Account exists | Returns `list[Transaction]` (may be empty) |

### `set_daily_withdraw_limit(account_id: str, limit: Decimal | None) -> None`

Set or remove the daily withdrawal limit.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Account is closed | `AccountClosedError` |
| `limit` is not `None` and `limit < 0` | `InvalidAmountError` |
| `limit == 0` | No withdrawals permitted (acts as a hard block) |
| `limit == None` | No limit (removes any previous limit) |
| Success | Sets `daily_withdraw_limit`; does **not** reset `withdrawn_today` |

### `accrue_interest(account_id: str, rate: Decimal) -> None`

Credit interest to a savings account.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Account is closed | `AccountClosedError` |
| Account is a checking account | `AccountNotSavingsError` |
| `rate < 0` | `InvalidAmountError` |
| Success | Adds `round(rate * balance, 2)` to balance; records `interest` transaction |

Even if the computed interest rounds to `0.00`, a transaction is still recorded.

### `statement(account_id: str) -> dict`

Return a summary dict with the account’s full transaction history.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Success | `{'opening': Decimal('0'), 'closing': Decimal, 'transactions': list[Transaction]}` |

`opening` is always `0` (accounts are created with zero balance).  `closing`
is the current balance.  Works for both open and closed accounts.

### `total_assets() -> Decimal`

Return the sum of all **open** account balances.  Never raises.

### `close_account(account_id: str) -> None`

Close an open account whose balance is exactly zero.

| Condition | Behaviour |
|---|---|
| Account does not exist | `AccountNotFoundError` |
| Account is already closed | `AccountClosedError` |
| `balance != 0` | `AccountBalanceNotZeroError` |
| Success | Sets `is_open = False`, records `closed_at`, appends a `closure` transaction |

---

## Failure Handling Philosophy

1.  **Fail fast** — validate all pre‑conditions before mutating any state.
2.  **Atomicity** — operations that touch multiple accounts (transfers) validate
    everything before making any change.
3.  **Explicit errors** — every failure mode has its own exception type so
    callers can discriminate without parsing strings.
4.  **No silent data loss** — closing requires a zero balance; withdrawing past
    zero is impossible.

---

## Edge‑Case Catalogue

| Scenario | Resolution |
|---|---|
| `deposit(amt=0)` | `InvalidAmountError` |
| `withdraw(amt=0)` | `InvalidAmountError` |
| `withdraw` on empty account | `InsufficientFundsError` |
| `transfer` self‑transfer | `TransferToSameAccountError` |
| `transfer` closed source | `AccountClosedError` |
| `transfer` closed destination | `AccountClosedError` |
| `close_account` with non‑zero balance | `AccountBalanceNotZeroError` |
| `close_account` already‑closed account | `AccountClosedError` |
| `accrue_interest` on checking | `AccountNotSavingsError` |
| `accrue_interest` with zero rate | Records a `0.00` interest transaction |
| `set_daily_withdraw_limit(limit=0)` | Disables all withdrawals |
| `set_daily_withdraw_limit(limit=None)` | Removes previous limit |
| Daily‑limit reset across midnight | Automatic on first withdrawal of new day |
| `history` of closed account | Returns all historical transactions |
| `balance` of closed account | Returns `0` (enforced at close time) |
| `total_assets` with only closed accounts | Returns `0` |
| Idempotent transfer replay | Silent no‑op when params match |

---

## Thread Safety

**Not thread‑safe.**  The implementation assumes single‑threaded access.
For concurrent use, callers should provide external locking.
