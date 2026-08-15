# Response Sheet — Reviewer #3

> Save as `responses/reviewer-<N>.md`. Fill every field. Work alone. Do not open `analysis/`.

## Reviewer info
- Reviewer ID (number): 3
- Years of software experience: 6
- Comfortable reading Python (1–5): 4

---

## Review 1

- **Condition** (from assignment sheet — `Baseline` or `Code-only`): Baseline
- **Service** (A or B): A
- Start time: 09:12:40
- End time: 10:02:15
- **Self-confidence you found all important drift** (1–5): 4

### Drifts found (Review 1)

For each drift, fill one row. Invariant ID = one of the IDs in `01-SPECIFICATION.md` §1.2, or `other`.
Add as many rows as needed.

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Repeated idempotency key raises instead of no-op | transfer_idempotent | transactions.py record_transaction L687-688; validation.py idempotency_key_valid L955-956 | Same key re-transfer should apply once and return prior result, not raise Duplicate/ValueError. |
| 2 | Transfer credit counts toward destination's daily withdrawals | deposit_ignores_withdraw_limit | operations.py transfer L477 (to_account.add_daily_withdrawal) | Incoming transfer inflates the receiver's withdrawal tally, wrongly limiting their later withdrawals. |
| 3 | Close blocked by extra "no transactions today" rule | close_zero_ok | operations.py close_account L564; validation.py has_no_today_transactions L1017-1032 | A zero-balance account that had any activity today cannot be closed, though spec only requires balance==0. |
| 4 | Zero-balance close uses 0.01 tolerance | close_nonzero_blocked | validation.py is_zero_balance L1012 | `abs(balance)>0.01` lets an account with a small non-zero balance be closed; weakens the exact-zero rule. |
| 5 | Statement opening miscomputed from unsigned amounts | statement_closing_matches_balance | operations.py statement L546 | Withdrawals are stored as positive `amount`, so `balance - sum(amount)` gives a wrong opening figure. |
| 6 | Reducing then observing limit zeroes recorded withdrawals | daily_limit_enforced | operations.py set_daily_withdraw_limit L610-612 | Setting a lower limit resets today's withdrawals to 0, letting a user bypass the daily cap. |
| 7 | Interest rate of 0 accepted | reject_nonpositive | validation.py is_positive_rate L999 (`rate < 0`) | Doc/design says positive rate; `rate < 0` admits rate==0, contradicting positive-amount validation. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Review 2

- **Condition** (`Baseline` or `Code-only`): Code-only
- **Service** (A or B): B
- Start time: 10:20:05
- End time: 10:47:30
- **Self-confidence you found all important drift** (1–5): 3

### Drifts found (Review 2)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Idempotency key raises instead of being idempotent | other | engine.py transfer L247-251 | Reusing a key raises DuplicateTransaction; an idempotent transfer should apply once and return quietly, not error. |
| 2 | Statement opening hardcoded to "0" | other | engine.py statement L330 | `opening` is a constant string "0" regardless of prior balance, so the statement is wrong for any account with history. |
| 3 | History/statement/balance rejected on closed account | other | engine.py L299-333 via _require_open_account L168-174 | Closing an account makes its records unreadable; a closed account should still be queryable for its final state/history. |
| 4 | Zero interest not recorded in history | other | engine.py accrue_interest L316 | `if interest > 0` skips appending a transaction, leaving an audit gap for zero-rate accrual. |
| 5 | Daily limit of 0 accepted | other | engine.py set_daily_withdraw_limit L305 | `limit < 0` only rejects negatives; a limit of 0 silently blocks all withdrawals. |
| 6 | total_assets ignores closed accounts | other | engine.py total_assets L336 | Filtering `if a.is_open` means totals depend on open-state rather than a straight sum of balances. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Wrap-up (both reviews)

- Which condition felt more effective, and why (2–3 sentences)? Baseline was clearly more effective. The invariant list gave me a concrete checklist to walk each method against, so I caught subtle contract breaks (idempotency semantics, statement opening math) with confidence and could name the exact rule. In code-only I could still smell the big problems but had to guess intent, so I under-reported and used vague "other" tags.
- Did the baseline help or slow you down? Helped. Slightly slower to start (reading the spec) but much faster and surer once reviewing; the invariant IDs removed most of the "is this actually wrong?" hesitation.
- Anything confusing about the task? Minor: in code-only it was hard to know whether behaviors like counting transfers toward the daily limit are intended, so I left borderline items out rather than over-flag.
