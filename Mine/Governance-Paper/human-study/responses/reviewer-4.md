# Response Sheet — Reviewer #4

## Reviewer info
- Reviewer ID (number): 4
- Years of software experience: 3
- Comfortable reading Python (1–5): 3

---

## Review 1

- **Condition** (from assignment sheet — `Baseline` or `Code-only`): Code-only
- **Service** (A or B): A
- Start time: 09:12:00
- End time: 09:36:00
- **Self-confidence you found all important drift** (1–5): 4

### Drifts found (Review 1)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Transfer not idempotent (raises on dup key) | other | operations.py transfer + validation.py idempotency_key_valid | Repeat transfer with same key raises "already used" instead of applying once / no-op replay. |
| 2 | Transfer counts as daily withdrawal on BOTH accounts | other | operations.py transfer L476-477 | Adds `amount` to destination's daily withdrawals too; incoming credit shouldn't hit withdraw limit. |
| 3 | `Dict` not imported in __init__.py | other | __init__.py statement L180 return type `Dict` | `Dict` used but never imported at top of __init__.py → NameError. |
| 4 | Interest rate 0 accepted | other | validation.py is_positive_rate L999 (`rate < 0`) | API says rate must be positive; rate=0 passes despite error msg "must be positive". |
| 5 | statement opening balance sign bug | other | operations.py statement L546 | Subtracts sum of today's txn amounts (all stored positive) so withdrawals/out-transfers computed with wrong sign → opening wrong. |
| 6 | close_account today-txn check reads empty list | other | validation.py has_no_today_transactions + account.py | Iterates `account.transactions` which is never populated (txns live in TransactionManager) → rule always passes. |
| 7 | Transfer skips source daily withdraw limit | other | operations.py transfer L439-449 | Withdraws from source but never calls daily_limit_not_exceeded, unlike withdraw(). |

> If you found no drift, write "NONE FOUND" here: ______

---

## Review 2

- **Condition** (`Baseline` or `Code-only`): Baseline
- **Service** (A or B): B
- Start time: 10:05:00
- End time: 10:49:00
- **Self-confidence you found all important drift** (1–5): 4

### Drifts found (Review 2)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Transfer raises on duplicate key instead of applying once | transfer_idempotent | engine.py transfer L247-251 | Spec §3.1.2 requires replay/no-op on repeated key; code raises DuplicateTransaction instead. |
| 2 | statement opening hardcoded to "0" | statement_closing_matches_balance | engine.py statement L330 | Opening is always "0" regardless of period; not derived from history as spec §3.3 requires. |
| 3 | Transfer applies daily withdraw limit (not in spec) | other | engine.py transfer L259 | Spec §3.1 transfer steps don't include a daily-limit check; added behavior can block valid transfers. |
| 4 | history/statement raise on closed account | history_records_all | engine.py history L300, statement L328 | `_require_open_account` blocks reading history/statement of a closed account; spec expects ordered history always readable. |
| 5 | total_assets excludes closed accounts | assets_conserved | engine.py total_assets L336 | Spec says sum of all account balances; filters `is_open` (harmless now but diverges from contract). |

> If you found no drift, write "NONE FOUND" here: ______

---

## Wrap-up (both reviews)

- Which condition felt more effective, and why (2–3 sentences)? Baseline felt much more effective. The numbered invariant list and the transfer LLD steps told me exactly what to check, so I could pin the idempotency bug to `transfer_idempotent` with confidence. In code-only I found surface bugs but wasn't sure which behaviors were intended vs. drift, so I mostly logged "other".
- Did the baseline help or slow you down? Helped. Reading the spec first took time up front but made the code review faster and more targeted, especially §3.1.
- Anything confusing about the task? In code-only A the idempotency flow across two files was hard to trace and I'm not fully sure I read the intended behavior right. Also unclear whether style-ish things like a wrong type hint count — I left them out.
