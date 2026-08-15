# Human Reviewer Study — Specification-Driven Drift Detection

**Goal:** Measure whether human reviewers, using an approved specification as a baseline, can
reliably catch *drift* (divergence between generated code and the agreed design) in AI-generated
code — and at what effort and agreement. This produces the human–AI teaming evidence for the
GAISS 2026 Track 08 paper.

This study answers three questions the model-only experiments cannot:

1. **Recall** — What fraction of real, planted drifts do reviewers catch when they review code
   against an approved baseline (spec + HLD + LLD)?
2. **Effort** — How long does a baseline-anchored drift review take?
3. **Agreement** — Do independent reviewers agree on what counts as drift (inter-rater reliability,
   Cohen's / Fleiss' kappa)?

We also run a **control**: half of each reviewer's review is done WITHOUT the baseline (code-only
review, "does this look right?") so we can show the baseline *causes* higher drift recall rather
than reviewers just being good.

---

## What you (the coordinator) do

1. Recruit **3–5 reviewers** (software engineers; students or professionals are both fine).
   No AI/ML expertise required — general code-review skill is enough.
2. Give each reviewer the packet in `materials/` and the response sheet
   `materials/RESPONSE-SHEET.md` (one copy per reviewer, renamed `responses/reviewer-<N>.md`).
3. Each reviewer works **independently** — no discussion until all are done.
4. Collect the filled sheets into `responses/`.
5. Run `analysis/score.py` to compute recall, effort, and kappa.

**Time per reviewer:** ~60–90 minutes. **No IRB needed** — this is an internal methods evaluation
of an engineering artifact, not human-subjects research on the reviewers themselves. (Confirm with
your institution if unsure; if IRB is required, this is minimal-risk / exempt category.)

---

## Study design (2×2 within-subject)

Every reviewer reviews **two** generated services:

| | Baseline provided (spec+HLD+LLD) | No baseline (code only) |
|---|---|---|
| **Service A** (bank) | Group 1 reviewers | Group 2 reviewers |
| **Service B** (bank, variant) | Group 2 reviewers | Group 1 reviewers |

This counterbalancing means every reviewer does one baseline-review and one code-only review, and
each service is seen in both conditions across reviewers. It removes "this reviewer is just good"
and "this service is just easy" as confounds.

**Assignment:** Coordinator fills `materials/ASSIGNMENT.md` before starting (odd reviewer IDs =
Group 1, even = Group 2 is the default).

---

## Files

```
human-study/
  README.md                     <- this file
  materials/
    ASSIGNMENT.md               <- coordinator fills reviewer->condition map
    00-INSTRUCTIONS.md          <- what a reviewer reads first
    01-SPECIFICATION.md         <- the approved baseline (spec + HLD + LLD) for the service
    02-CODE-serviceA.md         <- generated code to review (real generation, has real drifts)
    02-CODE-serviceB.md         <- second generated code (variant)
    RESPONSE-SHEET.md           <- reviewer fills this (copy per reviewer)
  responses/
    reviewer-<N>.md             <- filled sheets land here
  analysis/
    GROUND-TRUTH.md             <- the real planted drifts (coordinator only — DO NOT show reviewers)
    score.py                    <- computes recall / effort / kappa from responses
```

> **CRITICAL:** `analysis/GROUND-TRUTH.md` and `analysis/score.py` reveal the answers. Do **not**
> give reviewers access to the `analysis/` folder until they have submitted.
