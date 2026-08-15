# Experiment v4 — Complex Multi-Constraint Study (hidden executable test suites)

## Question
Does specification-first prompting (A1) beat chain-of-thought (A2) and direct (A0)
on COMPLEX, multi-constraint tasks — the regime the governance framework targets —
when measured by hidden, executable constraint tests?

## Why v4 (vs v3)
v3 used toy single-function tasks. Frontier models saturate them, and even on a weaker
model "think step by step" (A2) trivially finds the 1–2 edge cases, so specification (A1)
had no room to add value (A1 ≈ A2, ns). v4 uses 5 tasks with 7 INTERACTING constraints
each, scored by hidden pytest-style assertions (objective, no regex, no LLM judge).

## Method
- Tasks: rate_limiter, lru_ttl_cache, order_state_machine, retry_idempotent, expr_eval.
- Each: plain build prompt that does NOT name the 7 hidden constraints.
- Arms: A0 (direct) / A2 (CoT, no spec) / A1 (write a thorough spec, then implement).
- 4 samples per (task, arm). Generations via `opencode run --pure` (skill-free, deterministic).
- Scorer validated: known-good impl = 7/7 on all tasks; known-naive impl = 2–4/7 (discriminates).
- Code that fails to import scores 0 on all constraints AND is logged as a load failure,
  so "wrote wrong logic" is separated from "didn't compile".

## Models
- claude-opus-4.8: TOO STRONG — 3 of 5 tasks saturate at ~100% on ALL arms (no headroom).
  Run abandoned; cannot reveal a gap. (This is itself a finding: frontier models zero-shot
  these tasks.)
- deepseek-v4-flash-free: has headroom — used as the instrument.

## Result (DeepSeek V4, 5 tasks × 4 samples × 3 arms = 60 generations)

Raw (load failures count as 0):
| Arm | pass% | 95% CI | load-fail% |
|-----|-------|--------|-----------|
| A0 direct | 81.4 | [74, 86] | 5 |
| A2 CoT    | 83.6 | [62, 99] | 10 |
| A1 spec   | 89.3 | [79, 99] | 10 |

Separating the two axes (the honest view):
| Arm | load-fail rate | constraint-pass% (PARSED code only) |
|-----|----------------|-------------------------------------|
| A0 direct | 5%  | 85.7 |
| A2 CoT    | 10% | 92.9 |
| A1 spec   | 10% | **99.2** |

Per-task (A0 / A2 / A1):
- expr_eval:           85.7 / 100  / 75   (A1: 1 syntax-broken sample)
- lru_ttl_cache:       67.9 / 42.9 / 96.4
- order_state_machine: 82.1 / 82.1 / 100
- rate_limiter:        85.7 / 92.9 / 100
- retry_idempotent:    85.7 / 100  / 75   (A1: 1 syntax-broken sample)

Stats (n=5 tasks): paired Wilcoxon A1-vs-A2 p=1.0, A1-vs-A0 p=0.31; GEE OR≈1.6–1.9, p≈0.33–0.65.
=> trend favors spec-first but NOT statistically significant at n=5 tasks.

## Honest interpretation
1. When generated code PARSES, spec-first yields the most correct logic (99.2% constraint
   coverage) on complex stateful tasks — clearly above CoT (92.9%) and direct (85.7%).
   Big wins on stateful/multi-constraint logic (cache, state machine, rate limiter).
2. Spec-first writes MORE code, carrying a small syntax-failure tax (10% vs 5%). Honest cost.
3. With only 5 tasks the between-task variance swamps the mean gap, so the headline
   difference is a trend, not significance. Needs more tasks for power.
4. Reconciles with v3: toy tasks saturate (spec ≈ CoT); complex stateful tasks with a
   model that has headroom let spec-first separate on logic quality.

## Cross-study bottom line (v3 + v4, 3 models)
Specification-first prompting is NOT a reliable universal win over chain-of-thought.
Its benefit is task-dependent: negligible on simple tasks (CoT suffices) and positive but
not statistically established on complex stateful tasks, where it maximizes constraint
coverage at the cost of slightly more non-compiling output. This scopes — rather than
proves — the framework's premise.
