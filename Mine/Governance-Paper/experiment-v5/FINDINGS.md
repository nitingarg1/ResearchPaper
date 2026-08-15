# Experiment v5 — Large multi-file bank service, ONE-SHOT spec (superseded by v6)

## Question
Does specification-first help on a LARGE multi-file task (not toy functions)? First attempt,
using a one-shot spec prompt ("write a spec, then code" in a single generation).

## Method
- Task: in-memory bank service, 20 interacting invariants (overdraft, transfer atomicity,
  idempotency, audit completeness, type-checked interest, daily limits, statement integrity,
  lifecycle), scored by a HIDDEN EXECUTABLE suite (not regex). Builds a multi-file package.
- 3 arms: A0 direct / A2 chain-of-thought / A1 spec-first (all one-shot).
- Models: opencode/deepseek-v4-flash-free (strong here), opencode/north-mini-code-free (weak).
- Scorer validated: known-good = 20/20, known-naive = 10/20.

## Result (rescored with the fixed lazy-import scorer)
| Arm | DeepSeek-V4-flash | North-Mini-code |
|-----|-------------------|-----------------|
| A0 direct | 100.0% | 90.0% |
| A2 chain-of-thought | 100.0% | 0.0% (1/1 load fail) |
| A1 spec-first (one-shot) | 66.7% | 5.0% |

## Interpretation and WHY IT WAS SUPERSEDED
On the surface the one-shot spec arm UNDERPERFORMED direct generation (DeepSeek A1 66.7% vs
A0 100%; North-Mini spec/CoT collapsed). Two causes, both important:
1. SCORING ARTIFACTS. The initial scorer under-counted correct-but-stricter builds (Decimal
   money, richer statement key names, package layout, and later a lazy-import isolation bug).
   These were all fixed; good/bad references re-validated (20/20, 10/20).
2. ONE-SHOT CONFLATION. Cramming "spec + code" into a single generation is NOT how the framework
   works. The framework treats the spec as a SEPARATE governing artifact for a distinct
   generation step. Testing the one-shot form conflated "does a spec help" with "can the model
   spec-and-code in one turn without breaking."

This motivated experiment-v6 (STAGED spec: author SPEC.md, then implement from it in a fresh
step), which is the faithful test and shows the spec's benefit for weak models.

## Role in the paper
Not reported as a standalone result. Its lesson -- that one-shot spec conflates delivery mode --
is what makes Study B (v6) the correct experiment. The one-shot arm survives in Study B as the
key control showing spec-as-prompt adds nothing.

## Artifacts
experiment-v5/run_v5.py, rescore_v5.py, tasks/bank_service.py (validated scorer),
runs/<model>/results-v5.csv, results-v5-rescored.csv, run-log.jsonl.
