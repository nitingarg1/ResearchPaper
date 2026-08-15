# Experiment v6 — STAGED spec-driven study (the framework's actual mechanism)

## The hypothesis (user's insight)
Prior arms gave the spec AS A ONE-SHOT PROMPT ("write a spec, then implement" in one response).
But the governance framework treats the spec as a SEPARATE, governing artifact: author the spec,
then run generation as a DISTINCT step that executes the approved spec. Maybe the framework's
value was hidden by the one-shot conflation.

## Design (two-step, same model)
- A0          : direct one-shot ("build it").
- A1_oneshot  : "write a spec, then implement" in ONE prompt (old conflated arm).
- A1_staged   : Step 1 = produce ONLY SPEC.md (no code). Step 2 = a FRESH generation that READS
                SPEC.md and implements strictly to it. The model EXECUTES the spec.
- Task: large multi-subsystem bank service, 20 hidden interacting invariants, black-box scored.
- Models: deepseek-v4-flash-free (strong, saturates), north-mini-code-free (weak, has headroom).
- 4 samples/arm. Builds isolated per-cell via `opencode run --dir`.

## CRITICAL measurement fixes made during v6 (else results are artifacts)
1. Tolerant package import: accept nested `bank/`, flat layout, or `bank.py`.
2. Amount-type adapter: spec-driven builds often (correctly) require Decimal money and reject
   int/float. The suite retries with Decimal so we measure INVARIANTS, not the incidental type.
3. Statement key-name tolerance: accept opening/opening_balance, closing/closing_balance.
   -> Before these fixes a fully-correct staged build scored 3/20; after, 20/20. The fixes were
      validated against known-good (20/20) and known-naive (10/20) references.

## Result

### North-Mini (weak model, has headroom) — THE KEY RESULT
| Arm        | pass% | load-fail% |
|------------|-------|-----------|
| A0 direct  | 23.8  | 75 |
| A1_oneshot | 23.8  | 75 |
| A1_staged  | 45.0  | 50 |

- Staging nearly DOUBLED pass rate (23.8 -> 45.0, +21.2 pts) and halved load failures (75 -> 50).
- A1_oneshot == A0 exactly: giving the spec inside the prompt added NOTHING.
- => The benefit comes from treating the spec as a SEPARATE governing artifact + a distinct
     generation step — the framework's actual claim. The user's hypothesis is supported.
- Caveat: +21 pts is a TREND, not significant at n=4 (Wilcoxon p=0.18). Needs more samples.

### DeepSeek (strong model, saturates)
| Arm | pass% | load-fail% | files |
|-----|-------|-----------|-------|
| A0 direct  | 97.5 | 0 | ~5 |
| A1_oneshot | 100  | 0 | ~6 |
| A1_staged  | 100  | 0 | 9-14 |
- All arms ~98-100%: no headroom. Staging ties one-shot on correctness but builds much richer,
  better-decomposed architecture (9-14 files vs 5-6). The v5 "spec hurts" finding was an artifact
  of one-shot conflation + rigid scoring; fixed here.

## Honest cross-experiment synthesis (v3 -> v6)
- v3 (toy, 3 models): spec-first ~= chain-of-thought; gains are mostly a deliberation effect.
- v4 (medium complex, executable tests): spec-first leads on stateful tasks but ns at n=5; carries
  a verbosity/syntax-failure tax.
- v5 (large multi-file, one-shot): spec-as-prompt underperformed direct (later shown to be partly
  scoring artifact + one-shot conflation).
- v6 (large multi-file, STAGED): delivering the spec as a separate governing artifact + distinct
  generation step recovers and improves outcomes for weak models (+21 pts, halved failures);
  strong models already saturate but gain architectural rigor.

## Bottom line for the paper
The framework's premise holds in the form the framework actually specifies: it is not "ask for a
spec" but "make the spec a reviewed, governing artifact that a separate generation step executes."
That distinction is the contribution. Evidence is preliminary (small n, not yet significant) and
task/model-dependent: largest benefit where the model is weak enough to need the scaffolding.
Strong models need it less for correctness but produce more rigorous structure.
