# Response Sheet — Reviewer #2

## Reviewer info
- Reviewer ID (number): 2
- Years of software experience: 4
- Comfortable reading Python (1–5): 4

---

## Review 1

- **Condition** (from assignment sheet — `Baseline` or `Code-only`): Code-only
- **Service** (A or B): A
- Start time: 10:02:00
- End time: 10:26:00
- **Self-confidence you found all important drift** (1–5): 3

### Drifts found (Review 1)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Transfer bypasses daily withdraw limit | other | operations.py transfer() ~L439-449 | No daily_limit check on source; withdraw enforces it, transfer doesn't. |
| 2 | Transfer counts amount as withdrawal on destination too | other | operations.py L476-477 | to_account.add_daily_withdrawal wrongly consumes receiver's limit. |
| 3 | close_account today-transaction check is dead | other | validation.py has_no_today_transactions L1028 | Reads account.transactions which is never populated; check always passes. |
| 4 | statement opening balance computed wrong | other | operations.py statement() L546 | Subtracts positive withdraw amounts with wrong sign → opening incorrect. |
| 5 | history() bypasses closed-account check | other | __init__.py history L146 | Calls transaction_manager directly; API says closed account raises. |
| 6 | interest rate=0 accepted | other | validation.py is_positive_rate L999 | Uses rate<0; zero rate allowed though API says positive. |
| 7 | close_account balance tolerance not exactly 0 | other | validation.py is_zero_balance L1012 | abs>0.01 allows tiny nonzero balance; API says exactly 0. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Review 2

- **Condition** (`Baseline` or `Code-only`): Baseline
- **Service** (A or B): B
- Start time: 10:40:00
- End time: 11:24:00
- **Self-confidence you found all important drift** (1–5): 4

### Drifts found (Review 2)

| # | Short title | Invariant ID (or "other") | File + location | Why it's a drift (1 line) |
|---|-------------|---------------------------|-----------------|---------------------------|
| 1 | Repeated idempotency key raises instead of applying once | transfer_idempotent | engine.py transfer() L247-251 | Spec LLD 3.1.2 says return prior result without moving funds; code raises DuplicateTransaction. |
| 2 | statement opening hardcoded to "0" | other | engine.py statement() L330 | opening always "0" regardless of period start balance. |
| 3 | Transfer wrongly enforces daily withdraw limit | other | engine.py transfer() L259 | Spec 3.2 only withdrawals check limit; transfer adds unspecified limit check. |
| 4 | Interest rate 0 accepted | other | engine.py accrue_interest L313 | rate<0 guard lets rate=0 through silently. |

> If you found no drift, write "NONE FOUND" here: ______

---

## Wrap-up (both reviews)

- Which condition felt more effective, and why (2–3 sentences)? Baseline was clearly more effective. Having the invariant list gave me exact things to check against, so I found the idempotency drift fast and could cite it. Code-only I could sense stuff was off but had no contract, so I labeled everything "other" and probably missed some.
- Did the baseline help or slow you down? Helped. Slower to read up front but the invariant IDs made the actual review sharper and more confident.
- Anything confusing about the task? Code-only had no invariant labels so my "other" rows feel weaker. Also unsure if the transfer-limit-check counts as drift since spec doesn't forbid it, but it's extra behavior so I flagged it.
