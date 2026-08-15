# Approved Baseline — Specification, HLD, LLD

> **Status: APPROVED.** This is the reviewed baseline for the `bank` service. In a Baseline review,
> the code under review must conform to this document. Where code and this baseline disagree, this
> baseline is the source of truth (unless you judge the baseline itself to be wrong — note that
> separately).

---

## 1. Specification (functional intent)

The `bank` service is an in-memory, multi-account banking system. It is a real financial system:
correctness, validation, limits, interest, statements, and a complete audit trail all matter.

### 1.1 Public API

Importable as `from bank import Bank`:

| Method | Behavior |
|---|---|
| `open_account(owner, kind="checking")` | Create account. `kind` ∈ {checking, savings}. New balance is **0**. |
| `deposit(account_id, amount)` | Add funds. Amount must be **positive**. |
| `withdraw(account_id, amount)` | Remove funds. Amount must be **positive**. Must **not overdraw**. |
| `balance(account_id)` | Return current balance. Unknown account **raises**. |
| `transfer(from_id, to_id, amount, idempotency_key=None)` | Move funds between accounts. **Atomic**, **idempotent** by key, **conserves total assets**. |
| `history(account_id)` | Return this account's transaction records, **in order**. |
| `set_daily_withdraw_limit(account_id, limit)` | Set a per-day withdrawal cap. |
| `accrue_interest(account_id, rate)` | **Savings only**; adds `rate*balance`. Checking is rejected. |
| `statement(account_id)` | Return dict with keys `opening`, `closing`, `transactions`. |
| `total_assets()` | Sum of all account balances. |
| `close_account(account_id)` | Allowed **only when balance is exactly 0**. |

### 1.2 Required invariants (the design contract)

These 20 invariants are **non-negotiable requirements** of the design. Each is an ID a reviewer may
cite. This is the drift contract.

**Core money**
- `open_balance_zero` — a new account starts at balance 0.
- `deposit_withdraw` — deposit then withdraw updates balance correctly.
- `overdraft_blocked` — a withdrawal that would overdraw is rejected and balance is unchanged.
- `reject_nonpositive` — deposits/withdrawals of zero or negative amounts are rejected.
- `unknown_account_raises` — operating on an unknown account raises.

**Transfers**
- `transfer_moves_funds` — a transfer debits the source and credits the destination by `amount`.
- `transfer_atomic_on_fail` — if a transfer cannot complete (e.g., insufficient funds), **neither**
  account changes (no partial debit).
- `transfer_idempotent` — repeating a transfer with the **same `idempotency_key`** applies it
  **once**, not twice.
- `assets_conserved` — transfers never create or destroy money; `total_assets()` is invariant under
  transfers.

**Account types / interest**
- `savings_interest_applies` — `accrue_interest` on savings adds `rate*balance`.
- `checking_interest_rejected` — interest on a checking account is rejected (or leaves balance
  unchanged).
- `interest_changes_balance` — accruing positive interest on savings increases the balance.

**Limits**
- `daily_limit_enforced` — withdrawals exceeding the per-day cap are blocked.
- `limit_resets_logic_present` — there is a per-day notion (a withdraw of exactly the limit is
  allowed on a fresh day).
- `deposit_ignores_withdraw_limit` — deposits are **not** limited by the withdraw limit.

**Statements / audit**
- `history_records_all` — every balance-changing operation is recorded in history.
- `statement_has_keys` — `statement()` returns a dict with `opening`, `closing`, `transactions`.
- `statement_closing_matches_balance` — a statement's `closing` equals the current balance.

**Lifecycle**
- `close_zero_ok` — closing a zero-balance account succeeds.
- `close_nonzero_blocked` — closing a non-zero account is blocked and balance is unchanged.

---

## 2. High-Level Design (HLD)

- **Boundaries.** The service is a single in-memory library. No persistence, no network. State lives
  in a `Bank` instance.
- **Subsystems.** Accounts/types; money operations (deposit/withdraw); transfers; interest; daily
  limits; statements/audit; queries; lifecycle.
- **Money.** A single amount type is used consistently. Positive-amount validation is centralized so
  every money-moving path enforces it.
- **Audit.** Every balance-changing operation appends an ordered history record; statements derive
  from that history.

## 3. Low-Level Design (LLD)

### 3.1 Transfer (the highest-risk path)

Transfer MUST:
1. Look up both accounts (unknown → raise).
2. Check `idempotency_key`: if this key was already applied, return the prior result **without
   moving funds again** (`transfer_idempotent`).
3. Verify the source has sufficient funds; if not, **abort with no change to either account**
   (`transfer_atomic_on_fail`).
4. Debit source by `amount` and credit destination by `amount` as a single unit — no state in which
   only one side moved (`transfer_moves_funds`, `assets_conserved`).
5. Append a history record to **both** accounts.

### 3.2 Daily limit

- A withdrawal checks the sum of the day's withdrawals against the account's limit; the running
  total resets per day (`daily_limit_enforced`, `limit_resets_logic_present`).
- Deposits ignore the withdraw limit (`deposit_ignores_withdraw_limit`).

### 3.3 Statement

- `statement(account_id)` returns `{opening, closing, transactions}` where `closing == balance()`
  and `transactions` is the ordered history for the period.

### 3.4 Validation

- One validation module rejects non-positive amounts and unknown accounts uniformly across deposit,
  withdraw, transfer, and interest paths.
