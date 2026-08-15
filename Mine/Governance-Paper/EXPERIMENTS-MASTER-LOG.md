# Governance-Paper Experiments — Master Log (v3 → v8)

This file indexes all experiments run for the paper "A Specification-Driven Governance Framework
for AI-Assisted Software Engineering." Each experiment has its own dir with a runnable harness,
saved generations, run-log.jsonl, and (where present) a FINDINGS.md.

## Common method
- Generations via `opencode run --pure` (skill-free, deterministic) on free/available models.
- Arms always include a control (direct and/or chain-of-thought) so any spec effect is isolated.
- Hidden held-out criteria / executable tests; scorers validated against known-good and known-naive
  references (good = full score, naive = partial) BEFORE running models.
- Stats: task/sample-level paired tests (Wilcoxon) + GEE clustered on task; bootstrap CIs. We avoid
  pseudo-replication (do NOT treat clustered samples as independent).

## Experiments

### experiment-v3 — toy single-function tasks (3 arms, 2 models)
A0 direct / A2 chain-of-thought / A1 spec-first. 10 families x multi-sample.
Models: claude-opus-4.8, gpt-5.4. Result: spec-first ~= chain-of-thought (ns). Most of the
"47->97" style gain is a DELIBERATION effect, not specification. Decisive negative control.

### experiment-v4 — medium complex tasks, hidden EXECUTABLE tests (3 arms)
5 tasks (rate_limiter, lru_ttl_cache, order_state_machine, retry_idempotent, expr_eval), 7
interacting constraints each. Model: deepseek (opus saturated -> abandoned). Result: spec-first
leads on stateful tasks (99.2% constraint-pass on PARSED code vs 92.9% CoT vs 85.7% direct) but
ns at n=5; spec writes more code -> small syntax-failure tax. See experiment-v4/FINDINGS.md.

### experiment-v5 — large multi-file bank service, ONE-SHOT spec (3 arms)
20 interacting invariants, black-box scored. Models: deepseek (saturates), north-mini. Result:
spec-as-one-shot-prompt underperformed direct -- later shown to be partly a SCORING ARTIFACT
(Decimal money, statement key names, package layout) + one-shot conflation. Motivated v6.

### experiment-v6 — large bank service, STAGED spec (the framework's mechanism)
A0 direct / A1_oneshot (spec+code one prompt) / A1_staged (author SPEC.md, then a FRESH step
implements from it). Models: deepseek (saturates ~100%), north-mini (weak, headroom).
KEY RESULT: north-mini staged 45.0% vs oneshot/direct 23.8% (+21.2 pts, load failures 75%->50%).
A1_oneshot == A0 exactly: spec-in-prompt added nothing; spec as a SEPARATE GOVERNING ARTIFACT did.
Trend, ns at n=4 (p=0.18). See experiment-v6/FINDINGS.md.

### experiment-v7 — large tracker, vibe vs spec-execute vs spec+vibe (3 arms)
project_tracker: 5 entities, 22 invariants, builds 10-22 files. A_vibe (5-turn iterative, no spec)
/ A_spec (author SPEC.md, execute by PATH) / A_specvibe (spec + iterate). Models: mimo (reliable,
n=4), nemotron (UNUSABLE: free-tier rate limits -> empty builds; not reported). Result: spec ~=
vibe (87.5 vs 86.4, p=1.0); spec+vibe best (92.0, +5.6 vs vibe, p=0.18). See experiment-v7/FINDINGS.md.

### experiment-v8 — complexity-scaling: vibe error-proneness vs spec reliability (DONE)
Tested the thesis: as a feature grows (10-20 files, many edge cases), VIBE becomes error-prone/
unsafe while SPEC-DRIVEN is more reliable and the checked-in spec is the source of truth for updates.
payroll_pipeline (26 edge-case constraints), instrumented error-rate/turns/time + update phase.
Models: mimo, north-mini, n=3.
RESULT (honest): EFFICIENCY supported -- spec used 2 turns vs vibe's 5 and ~half the wall-clock time
at comparable error. RELIABILITY thesis NOT supported -- both vibe AND spec had catastrophic (100%)
failures on weak/mid models; avg error rates similar (vibe 37-53%, spec 50-54%). On weak free models
the dominant failure is model flakiness, which swamps the approach effect. See experiment-v8/FINDINGS.md.

## Scorer integrity check (IMPORTANT — done after v8)
A lazy-import bug was found in the v5-v8 black-box scorers: the `_import` helper removed the cell
from `sys.path` and purged `sys.modules` in a `finally` block right after returning the class, so
generated packages that import submodules LAZILY (on first method call) silently failed every test
even though they worked when imported normally. This falsely scored North-Mini's v8 payroll build as
0/26 when it was actually 26/26. Fix: keep `path` on `sys.path` and the module cached on the success
path; only clean up on failure. After the fix, re-scoring CONFIRMED the headline findings are robust:
- v6 re-scored: North-Mini A0/oneshot/staged = 23.8/23.8/45.0 (unchanged, +21.2 staged); DeepSeek ~100 all.
- v7 re-scored: mimo vibe/spec/spec+vibe = 87.5/88.6/92.0 (unchanged).
So the bug materially affected only v8 (caught before drawing conclusions). v3/v4 used single-module
generations (no lazy package imports) and are unaffected.

## Cross-experiment conclusion (current, honest)
The spec's DELIVERY MODE matters more than its mere presence:
- spec inlined in one prompt  -> no benefit over direct/vibe.
- spec as a separate GOVERNING artifact (+ iteration) -> best results; biggest gains when the
  model/team is weak enough to need scaffolding. Strong models saturate and need it less for
  correctness but produce more rigorous structure.
All effects are PRELIMINARY: small n, trends at p~0.18 (not significant), model/task-dependent.
Apparatus is solid and reusable; statistical power and a direct test of the full review-gate/
drift loop are the main gaps before strong empirical claims.
