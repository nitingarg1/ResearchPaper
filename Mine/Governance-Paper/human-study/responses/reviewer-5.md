# Response Sheet — Reviewer #5

> Save as `responses/reviewer-<N>.md`. Fill every field. Work alone. Do not open `analysis/`.

## Reviewer info
- Reviewer ID (number): 5
- Years of software experience: 10
- Comfortable reading Python (1–5): 5

---

## Review 1

- **Condition** (from assignment sheet — `Baseline` or `Code-only`): Baseline
- **Service** (A or B): A
- Start time: 09:02:00
- End time: 09:58:00
- **Self-confidence you found all important drift** (1–5): 5

### Drifts found (Review 1)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Idempotent transfer raises instead of replaying once | transfer_idempotent | transactions.py `record_transaction` L687-688; operations.py `transfer` L451-465; validation.py `idempotency_key_valid` L955-956 | Repeating a transfer with same key raises `ValueError`/`ValidationError` "already used" instead of applying once and returning the prior result — spec §3.1 step 2 says return prior result without moving funds. |
| 2 | Transfer credits count as destination "withdrawal" | deposit_ignores_withdraw_limit | operations.py `transfer` L475-477 | `to_account.add_daily_withdrawal(...)` charges the incoming (credit) side against the destination's daily withdraw limit; a credit must not consume the withdraw cap. |
| 3 | Transfer bypasses daily withdraw limit on source | daily_limit_enforced | operations.py `transfer` L439-456 | Transfer never calls `daily_limit_not_exceeded`, so the source can move funds past its daily cap while still polluting the counter. |
| 4 | Transfer not atomic — debit/credit before idempotency record can raise | transfer_atomic_on_fail | operations.py `transfer` L455-465 | Balances are mutated at L455-456, then `record_transaction` (L458) re-checks idempotency and can raise, leaving both accounts already moved with no rollback (partial state). |
| 5 | Interest accepts zero rate (docstring "positive") | reject_nonpositive | validation.py `is_positive_rate` L999 | Guard is `rate < 0`, so `rate == 0` is accepted despite "must be positive"; non-positive rate should be rejected on the interest path. |
| 6 | close_account adds extra "no today's transactions" precondition | close_zero_ok | operations.py `close_account` L564; validation.py `has_no_today_transactions` L1018 | Spec allows closing any zero-balance account; requiring "no transactions today" adds an un-specified condition that blocks a valid zero-balance close. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Review 2

- **Condition** (`Baseline` or `Code-only`): Code-only
- **Service** (A or B): B
- Start time: 10:20:00
- End time: 10:53:00
- **Self-confidence you found all important drift** (1–5): 4

### Drifts found (Review 2)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | statement `opening` hardcoded to "0" | other | engine.py `statement` L327-333 | Opening balance is always `"0"` regardless of prior balance, so opening never reflects the true start-of-period balance and won't reconcile with closing minus period activity. |
| 2 | Idempotent transfer raises instead of no-op replay | other | engine.py `transfer` L247-251 | Reusing an idempotency key raises `DuplicateTransaction`; a true idempotent call should apply exactly once and safely return on replay, not error. |
| 3 | history/statement/balance unavailable after close | other | engine.py `_require_open_account` L168-174, used by `history` L300, `statement` L328, `balance` L238 | Closing an account makes its history/statement/balance raise, so audit records become unreadable once closed — queries should still work post-close. |
| 4 | Transfer not atomic / no rollback on later failure | other | engine.py `transfer` L264-297 | Debit then credit are applied in sequence with no try/rollback; any failure after the debit (or partial append) leaves source debited without a consistent unwind. |
| 5 | total_assets excludes closed accounts | other | engine.py `total_assets` L336 | Sum filters `if a.is_open`; relies on closed balances being 0 but silently drops any residual, so the total isn't a true sum of all account balances. |
| 6 | set_daily_withdraw_limit allows zero limit | other | engine.py `set_daily_withdraw_limit` L305-307 | Only `limit < 0` is rejected, so a limit of 0 is accepted, which would silently block all withdrawals with no validation feedback. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Wrap-up (both reviews)

- Which condition felt more effective, and why (2–3 sentences)? Baseline was clearly more effective. The invariant list in §1.2 gave me a concrete checklist to test each money path against, so I could name exactly which contract the idempotency and daily-limit bugs broke. Code-only I still found the same class of issues by reasoning about a correct implementation, but I was less certain which behaviors were intended (e.g., closed-account query access) versus genuine drift.
- Did the baseline help or slow you down? Helped. The LLD transfer steps (§3.1) let me pinpoint the atomicity and idempotency drift fast instead of inferring intent.
- Anything confusing about the task? Code-only had no invariant IDs, so several real findings had to be filed as "other" even though they map to obvious contracts; the opening-balance and idempotency issues in B are the ones I'm most confident are true drift.
