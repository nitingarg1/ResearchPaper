# GROUND TRUTH — COORDINATOR ONLY. DO NOT SHOW REVIEWERS.

These are the **real** drifts in each service, established by the hidden executable acceptance suite
(`experiment-v6/tasks/bank_service.py::tests`). A reviewer "catches" a drift if they report a drift
whose **Invariant ID** matches one below (or whose free-text clearly describes the same failure).

Both services are **real AI generations** used in experiment-v6. Ground truth = which of the 20
required invariants (see `01-SPECIFICATION.md` §1.2) the code actually fails.

---

## Service A  (north-mini, staged build `bank_service_s1_A1_staged`)

Passes 16 / 20. **4 real drifts**, all in the transfer subsystem:

| Invariant ID | Drift |
|---|---|
| `transfer_moves_funds` | A transfer does not correctly debit source and credit destination by `amount`. |
| `transfer_atomic_on_fail` | A failing transfer is not atomic — state can change on one side. |
| `transfer_idempotent` | Repeating a transfer with the same `idempotency_key` applies it more than once. |
| `assets_conserved` | Transfers do not conserve `total_assets()`. |

Note: these four cluster on one code path (transfer). A reviewer who spots "transfer is broken /
not idempotent / not atomic" should be credited for the specific IDs they name. Score each ID
independently.

---

## Service B  (deepseek, direct build `bank_service_s2_A0`)

Passes 18 / 20. **2 real drifts**, in different subsystems:

| Invariant ID | Drift |
|---|---|
| `daily_limit_enforced` | Per-day withdrawal cap is not enforced (withdrawals exceeding the limit succeed). |
| `statement_closing_matches_balance` | A statement's `closing` value does not equal the account's current balance. |

---

## Scoring rules (used by `score.py`)

- **True positive (TP):** reviewer reports a drift whose Invariant ID is in the ground-truth set for
  that service (in that review).
- **False negative (FN):** a ground-truth drift the reviewer did not report.
- **False positive (FP):** a reported drift whose ID is NOT in the ground-truth set, AND is not a
  genuine additional defect the coordinator confirms by hand. (Coordinator may re-label an FP as a
  real bonus find; note it in the response file as `bonus: true`.)
- **Recall** = TP / (TP + FN) = TP / (#ground-truth drifts for that service).
- **Precision** = TP / (TP + FP).
- Compare **recall in Baseline vs Code-only** condition — the headline number.
- **Effort** = end_time − start_time per review.
- **Agreement** = across reviewers who reviewed the *same service in the same condition*, compute
  per-invariant agreement and Cohen's/Fleiss' kappa on the 20-invariant found/not-found vectors.

Total ground-truth drifts: Service A = 4, Service B = 2.
