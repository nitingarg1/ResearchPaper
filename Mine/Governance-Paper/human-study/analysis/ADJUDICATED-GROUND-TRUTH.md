# Adjudicated Ground Truth (coordinator pass) — Service A & B

After the 5 reviewers submitted, the coordinator adjudicated every distinct drift claim against the
actual code (not only the executable suite). A claim is a **real drift** if it is verifiable in the
source. This corrects two scoring artifacts:

1. The executable suite tested only a subset of the 20 invariants, so real drifts it never exercised
   were wrongly counted as false positives.
2. Code-only reviewers filed real drifts as `other` (no invariant list), so ID-matching missed them.

Below, each drift has a stable **canonical ID**, whether it was in the original executable ground
truth, and whether it is code-verified real. Recall is re-computed against this adjudicated set.

## Service A (north-mini staged build) — adjudicated real drifts

| Canonical ID | In exec GT? | Code-verified | Description |
|---|---|---|---|
| `A_transfer_idempotent_raises` | yes (`transfer_idempotent`) | ✅ | Repeated key raises instead of replay-once (validator + transactions.py) |
| `A_transfer_not_atomic` | yes (`transfer_atomic_on_fail`) | ✅ | Debit/credit before idempotency record; can leave partial state |
| `A_transfer_moves_funds` | yes | ✅ | Transfer debit/credit incorrect under the suite |
| `A_assets_conserved` | yes | ✅ | Total assets not conserved under transfer |
| `A_transfer_credits_dest_withdrawal` | no | ✅ | operations.py L182-183: `to_account.add_daily_withdrawal` charges the credited side |
| `A_transfer_bypasses_source_limit` | no | ✅ | transfer never calls daily-limit check on source |
| `A_close_extra_today_txn_rule` | no | ✅ | `has_no_today_transactions` adds an un-specified close precondition |
| `A_zero_close_tolerance` | no | ✅ | `is_zero_balance` uses `abs>0.01`, not exactly 0 |
| `A_statement_opening_signbug` | no | ✅ | opening = balance − sum(positive amounts): wrong sign |
| `A_interest_rate_zero_accepted` | no | ✅ | `is_positive_rate` uses `rate<0`, admits 0 |
| `A_limit_reset_on_setlimit` | no | ✅ | set_daily_withdraw_limit resets today's tally (bypass) |

**Adjudicated real-drift count for Service A = 11.** (Reviewers collectively surfaced all 4 exec-GT
drifts plus 7 real drifts the suite did not test. `Dict` NameError from R4 is a genuine build defect
but of a different class — counted separately as a bonus, not in the drift denominator.)

## Service B (deepseek direct build) — adjudicated real drifts

| Canonical ID | In exec GT? | Code-verified | Description |
|---|---|---|---|
| `B_daily_limit_not_enforced` | yes (`daily_limit_enforced`) | ✅ | Withdraw limit not enforced |
| `B_statement_closing_mismatch` | yes (`statement_closing_matches_balance`) | ✅ | closing ≠ balance |
| `B_statement_opening_hardcoded` | no | ✅ | engine.py L330 opening always "0" |
| `B_transfer_idempotent_raises` | no | ✅ | Reused key raises DuplicateTransaction |
| `B_transfer_applies_withdraw_limit` | no | ✅ | transfer adds un-specified daily-limit check |
| `B_closed_account_unqueryable` | no | ✅ | history/statement/balance raise after close |
| `B_transfer_not_atomic` | no | ✅ | debit/credit with no rollback |
| `B_total_assets_excludes_closed` | no | ✅ | total_assets filters is_open |
| `B_interest_zero_not_recorded` | no | ✅ | zero-rate accrual not appended (audit gap) |
| `B_daily_limit_zero_accepted` | no | ✅ | limit of 0 accepted |

**Adjudicated real-drift count for Service B = 10.**

## How to re-score

Recall is computed per review as (distinct real drifts the reviewer reported) / (adjudicated real
drift count for that service). A reported item counts if its title/why clearly maps to a canonical
ID above, regardless of whether they wrote the exact invariant ID or `other`. This is the
coordinator's human adjudication, recorded here for transparency and reproducibility.

The per-reviewer adjudicated tallies are encoded in `analysis/adjudicated.csv` and re-scored by
`analysis/score_adjudicated.py`.
