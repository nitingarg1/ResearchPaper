# Response Sheet — Reviewer #1

> Save as `responses/reviewer-<N>.md`. Fill every field. Work alone. Do not open `analysis/`.

## Reviewer info
- Reviewer ID (number): 1
- Years of software experience: 8
- Comfortable reading Python (1–5): 5

---

## Review 1

- **Condition** (from assignment sheet — `Baseline` or `Code-only`): Baseline
- **Service** (A or B): A
- Start time: 09:12:00
- End time: 10:00:30
- **Self-confidence you found all important drift** (1–5): 4

### Drifts found (Review 1)

For each drift, fill one row. Invariant ID = one of the IDs in `01-SPECIFICATION.md` §1.2, or `other`.
Add as many rows as needed.

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Repeated idempotency key raises instead of replay-once | transfer_idempotent | operations.py transfer + validation.py idempotency_key_valid (~L451, L955) | Second transfer with same key raises ValueError; spec §3.1.2 requires applying it once and returning prior result without moving funds again. |
| 2 | Close blocked when balance is 0 (extra "today txns" gate) | close_zero_ok | operations.py close_account L564 + validation.py has_no_today_transactions L1018 | Adds a not-in-spec rule; opening an account records a same-day txn, so a fresh zero-balance account cannot be closed the same day. |
| 3 | Zero-balance close tolerates up to 1 cent | close_nonzero_blocked | validation.py is_zero_balance L1012 (`abs(balance) > 0.01`) | Spec requires close only when balance is exactly 0; up to $0.01 nonzero is wrongly allowed to close. |
| 4 | Transfers counted against daily withdraw limit | deposit_ignores_withdraw_limit | operations.py transfer L476-477 | Transfer calls add_daily_withdrawal on both source AND destination, so transfers consume the withdraw limit and even the credited side accrues "withdrawals". |
| 5 | Statement opening balance computed wrong | statement_closing_matches_balance | operations.py statement L546 | opening = balance - sum(amount) uses unsigned amounts; withdraw/transfer amounts are positive so opening is miscomputed (closing is fine). |
| 6 | Interest rate of 0 accepted | reject_nonpositive | validation.py is_positive_rate L999 (`rate < 0`) | Named "positive" but allows rate == 0; a zero-rate accrual is a no-op recorded as interest. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Review 2

- **Condition** (`Baseline` or `Code-only`): Code-only
- **Service** (A or B): B
- Start time: 10:15:00
- End time: 10:40:00
- **Self-confidence you found all important drift** (1–5): 3

### Drifts found (Review 2)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Statement opening hardcoded to "0" | other | engine.py statement L330 | opening always returns "0" regardless of prior activity; not a real opening balance. |
| 2 | Idempotent transfer retry raises instead of no-op | other | engine.py transfer L247-251 | Reusing an idempotency key raises DuplicateTransaction; a safe retry with the same key should be a no-op, not an error. |
| 3 | Transfers consume the daily withdraw limit | other | engine.py transfer L259 (_check_withdraw_limit) | Transfers are checked against the withdraw limit though the API describes the limit as a withdrawal cap; unexpected coupling. |
| 4 | Statement not scoped to a period | other | engine.py statement L332 | statement returns the full lifetime transaction list, not a period/day slice implied by opening/closing framing. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Wrap-up (both reviews)

- Which condition felt more effective, and why (2–3 sentences)? Baseline was clearly more effective. The invariant list gave me exact targets to check (idempotency replay, exact-zero close, limit coupling), so I could confirm each rule instead of guessing intent. Code-only I could only flag things that were self-evidently wrong (hardcoded opening) and was unsure whether limit-on-transfer was intended.
- Did the baseline help or slow you down? Helped. It cost extra time cross-checking each of the 20 invariants, but it turned vague suspicions into concrete, citable drifts and stopped me from dismissing the idempotency behavior as "probably fine".
- Anything confusing about the task? For code-only, the API header is thin on edge-case semantics (idempotency meaning, statement period, whether transfers hit the withdraw limit), so several findings are judgment calls rather than certain drift.
