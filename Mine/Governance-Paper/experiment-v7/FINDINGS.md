# Experiment v7 — Vibe-coding vs Spec-execute vs Spec+Vibe (large 10-20 file tasks)

## Refined protocol (per user direction)
- Task big enough that one prompt cannot specify it: `project_tracker`, 5 entities (User, Project,
  Task, Comment, Label), 22 hidden interacting invariants (permissions, status workflow, cascade
  delete, referential integrity). Black-box scored. Builds reliably produced 10-22 files.
- A_vibe     : MULTI-STEP iterative prompts (human-style vibe coding), NO spec. 5 turns.
- A_spec     : model AUTHORS SPEC.md, then is given the FILE PATH and told to read+execute it
               (spec governs a separate generation step; spec NOT inlined in the prompt).
- A_specvibe : author SPEC.md, then iterate 5 turns, each told to follow SPEC.md at <path>.
- Turn-matched. Builds isolated per cell via `opencode run --dir`; later turns extend prior files.

## Models
- mimo-v2.5-free  : RELIABLE instrument. 4 samples. Every cell built 12-13 files, 0 load failures.
- nemotron-3-ultra-free : UNUSABLE on free tier. Severe rate-limiting (ResourceExhausted). 5/6
  cells produced ZERO files (turns exhausted retries); the 1 that built (15 files) failed to export
  a top-level Tracker. NOT reported as a finding -- it is a capacity artifact, not a model result.

## Result (mimo, n=4, ~12-13 files/cell)
| Arm        | pass% | load-fail% | mean files |
|------------|-------|-----------|-----------|
| A_vibe     | 86.4  | 0 | 12.0 |
| A_spec     | 87.5  | 0 | 12.2 |
| A_specvibe | 92.0  | 0 | 13.0 |

Deltas: spec - vibe = +1.1 (p=1.0); spec+vibe - vibe = +5.6 (p=0.18); spec+vibe - spec = +4.5 (p=0.88).

## Honest interpretation
1. On a competent model at 10-20 file scale, SPEC-EXECUTE ALONE ~= VIBE CODING (87.5 vs 86.4,
   p=1.0). Handing the model a spec to execute is no better than iteratively vibe-coding the same
   system. (Consistent with v3's spec ~= chain-of-thought on simple tasks.)
2. SPEC + ITERATION trends best (92%, +5.6 over vibe) -- this is essentially the full framework
   loop (a governing spec PLUS iterative refinement/reconciliation). But NOT significant at n=4
   (p=0.18). A trend, not proof.
3. All arms build 12-13 files reliably; at this scale mimo is competent enough that prompt strategy
   matters only modestly.

## Cross-experiment synthesis (v3 -> v7)
- v3 (toy): spec-first ~= chain-of-thought; gains are a deliberation effect.
- v4 (medium): spec-first leads on stateful tasks, ns at n=5; verbosity/syntax tax.
- v5 (large one-shot): spec-as-prompt underperformed (scoring artifact + one-shot conflation).
- v6 (large, STAGED): spec as a SEPARATE governing artifact nearly doubled a weak model's pass rate
  (North-Mini 23.8 -> 45.0, +21 pts) vs spec-as-prompt==direct; strong model saturated.
- v7 (large, vibe vs spec-execute vs spec+vibe): spec-execute ~= vibe; spec+iteration trends best
  (+5.6, ns at n=4). nemotron unusable (rate limits).

## Overall, defensible conclusion
The delivery MODE of the specification matters more than the spec's presence:
- Spec inlined in a single prompt  -> no benefit over direct/vibe.
- Spec as a separate GOVERNING artifact + a distinct generation step (and ideally iteration on top)
  -> the best results, and the largest benefit when the model/team is weak enough to need scaffolding.
This supports the framework's MECHANISM (reviewed spec governs generation, then reconcile/iterate)
rather than the simplistic claim "asking for a spec improves code." Evidence is preliminary:
small n, effects are trends (p~0.18) not significant, and strongly model- and task-dependent.
Free-tier rate limits (nemotron) and frontier-model saturation (opus) both limit the usable range.
