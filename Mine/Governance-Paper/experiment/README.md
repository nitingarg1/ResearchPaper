# Experiment: Quantifying SDD Benefit on a Premium-Payment Microservice

Reproducible artifacts for the empirical study (Section IV.5). Same scenario as the
qualitative case study, but instrumented to produce data. Run both arms, count
defects by detection stage, compute the SDD benefit with `benefit.py`.

## Task
Premium-payment microservice: accept payment, validate policy, apply to balance,
emit payment-confirmed. Regulated domain → idempotency + full audit record required.

## Arms
- **A0 Unconstrained:** informal 2-sentence prompt → generate → tests → human review
- **A1 SDD:** reviewed spec/HLD/LLD baseline → generate → drift detection → reconcile

## Files
- `prompt-A0-unconstrained.md` — the weak prompt (common practice)
- `prompt-A1-sdd.md` — the reviewed spec brief
- `injected-defects.csv` — the 6 candidate defects + where each arm catches them
- `benefit.py` — computes Shift-Left Score, escaped-defect rate, SDD benefit ratio
- `results.json` — measured output (produced by benefit.py)

## Metric (SDD benefit)
Each defect d caught at stage s with cost weight w(s): spec=1, drift=3, review=10, prod=100.
`EscapeCost(arm) = Σ w(stage_caught[d])`. `Benefit = EscapeCost(A0)/EscapeCost(A1)`.
Higher = SDD caught defects earlier/cheaper. ShiftLeft% = defects caught pre-checkin.
