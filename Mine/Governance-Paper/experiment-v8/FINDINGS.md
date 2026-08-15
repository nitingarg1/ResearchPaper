# Experiment v8 — Complexity-scaling: vibe error-proneness vs spec reliability (HONEST RESULT)

## Thesis tested
"As a feature grows complex (10-20 files, many edge cases: null/empty/non-integer/negative/boundary/
duplicate), VIBE coding becomes error-prone and unsafe, while SPEC-DRIVEN is more reliable, and the
checked-in spec becomes the source of truth for future updates."

## Task & method
payroll_pipeline: 26 hidden edge-case constraints (validation rejects, overtime rule, bulk partial
success, unknown-employee handling). Black-box executable scorer, validated good=26/26 / naive=13/26.
Arms: A_vibe (5 iterative turns, no spec) vs A_spec (author SPEC.md, then implement from it by path).
Instrumented: error-rate (% constraints failed; load failure => 100%), TURNS, wall-clock TIME.
Plus a future-update phase (add a 'bonus' field) measuring regression on the original 26.
Models: mimo-v2.5-free, north-mini-code-free. n=3 samples (some arms effectively n=2 due to whiffs).
NOTE: scorer lazy-import bug (see master log) was fixed BEFORE these numbers; good/bad re-validated.

## Results (initial build)
mimo:
  A_vibe  err_rates [0, 57.7, 100]  avg 52.6%  | 5 turns | 1501 s avg
  A_spec  err_rates [0, 100]        avg 50.0%  | 2 turns |  708 s avg
north-mini:
  A_vibe  err_rates [7.7, 3.8, 100] avg 37.2%  | 5 turns | 2109 s avg
  A_spec  err_rates [7.7, 100]      avg 53.9%  | 2 turns | 1200 s avg

## HONEST interpretation (the thesis is only PARTLY supported)
1. RELIABILITY: NOT supported. Both vibe AND spec have a catastrophic-failure sample (100% error)
   in nearly every condition; average error rates are similar (vibe 37-53%, spec 50-54%). With
   weak/mid models on a hard 26-edge-case task, BOTH approaches are unreliable. We cannot claim
   spec-driven is more reliable from this data.
2. EFFICIENCY: SUPPORTED and robust. Spec-driven consistently used FEWER TURNS (2 vs 5) and ~HALF
   the wall-clock time (mimo 708 vs 1501 s; north-mini 1200 vs 2109 s) at comparable error rates.
3. FAILURE MODES differ: vibe 100%-fail = produced broken code; spec 100%-fail = wrote SPEC.md but
   the implement step generated NO code (two-step flakiness with weak models). Both are model-
   flakiness failures, not intrinsic approach-correctness failures.
4. UPDATE/regression phase: at this model strength results were dominated by the same flakiness, so
   the "spec as durable source of truth lowers regressions" claim is NOT cleanly demonstrated here.

## What this means
- The clean, defensible v8 finding is EFFICIENCY (spec reaches comparable results in far fewer
  turns/time), NOT reliability.
- The reliability/safety thesis would need STRONGER models (so the floor isn't model flakiness) or
  many more samples to separate approach-error from model-error. On weak free models, the dominant
  failure is the model itself, which swamps any approach effect.
- Combined with v6 (staged spec helps a weak model +21 pts) and v7 (spec+iterate trends best), the
  honest cross-study story remains: spec DELIVERY MODE and EFFICIENCY are where the signal is;
  a clean "vibe is unsafe, spec is safe" reliability claim is NOT yet established by our data.

## Caveat
Free-tier models (mimo, north-mini, nemotron) are flaky and rate-limited; opus/deepseek saturate.
The usable middle band where approach effects are cleanly measurable is narrow. A rigorous version
needs paid mid-strength models, many samples, and multiple task families.
