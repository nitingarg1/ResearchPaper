# Experiment v3 — Toy single-function tasks: specification vs. deliberation

## Question
When a "specification-first" prompt improves generated code, is the gain due to *specification*
or merely to *deliberation* (thinking about edge cases before coding)? This is the negative
control that the original paper's "47% -> 97%" claim lacked.

## Method
- 10 generic task families (parse_int, divide, list_avg, get_item, read_file, url_fetch,
  password_check, json_load, sqrt, trim_spaces), 5 samples per arm.
- 3 arms:
  - A0 (direct): "write the code".
  - A2 (chain-of-thought): "reason about edge cases first, then code" -- NO specification written.
  - A1 (spec-first): "write a short spec as comments, then implement to it".
- Held-out design: 2 robustness criteria per family, named in NO prompt (empty/None handling,
  bounds, explicit error handling). Deterministic regex checker.
- Models: github-copilot/claude-opus-4.8 and github-copilot/gpt-5.4. Generations via
  `opencode run --pure` (skill-free). Analysis at task-family level (n=10) with paired Wilcoxon
  + GEE clustered on family, to avoid pseudo-replication.

## Result (adherence %, held-out criteria)
| Arm | Claude Opus 4.8 | GPT-5.4 |
|-----|-----------------|---------|
| A0 direct | 59.0 | 47.0 |
| A2 chain-of-thought | 95.0 | 99.0 |
| A1 spec-first | 92.0 | 100.0 |

Decisive contrast A1 vs A2 (spec's marginal value over deliberation): -3.0 pts (Opus),
+1.0 pts (GPT-5.4). Not significant on either model (paired Wilcoxon over 10 families,
p ~ 0.28 and p ~ 0.32).

## Interpretation
Chain-of-thought captures almost the entire gain; writing a specification adds essentially
nothing beyond it on these simple tasks. The large apparent benefit of "specifying first" is
mostly a DELIBERATION effect, not a specification effect. This refutes the original paper's
implicit claim that specification prompting itself drives the quality gain, and it is the
control every "spec-first improves code" claim should include.

## Role in the paper
This is Study A in Section IV.5. It is reported against our own interest (it removes the flashy
"47->97" number) because it is what the data show, and it materially strengthens the paper's
credibility.

## Artifacts
experiment-v3/run_study_v3.py (harness, 3 arms, multi-sample, multi-model, --pure),
analyze_v3.py (task-level stats), runs/<model>/results-v3.csv + run-log.jsonl.
