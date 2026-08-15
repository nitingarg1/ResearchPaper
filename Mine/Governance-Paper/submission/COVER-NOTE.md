# Cover Note / Response to Review

**Paper:** A Specification-Driven Governance Framework for AI-Assisted Software Engineering

We thank the reviewers for the earlier feedback, which substantially improved this paper. The most important change in this revision is that we replaced a single, overstated empirical claim with three controlled studies that report what our experiments actually support — including a result that weakens a convenient narrative. We summarize the changes below.

## Summary of the change

The previous version reported a held-out study in which a "specification-first" prompt raised adherence to unstated quality criteria from 47% to 97%, and described this as a statistically significant effect of *specification discipline*. On further experimentation we found this framing was not defensible, and we have removed it. The revised Section IV.5 reports three controlled studies instead:

- **Study A (specification vs. deliberation).** We added a chain-of-thought control arm. Across two strong models, chain-of-thought captures almost all of the apparent "spec-first" gain, and writing a specification adds little beyond it (spec-first vs. chain-of-thought not significant, paired Wilcoxon p ≈ 0.28 and 0.32). We now state plainly that the large apparent benefit of "specify first" is largely a reasoning effect, and that claims to the contrary must control for deliberation. We report this even though it removes our strongest-sounding number, because it is what the data show.

- **Study B (delivery mode).** On a larger task (a banking service with twenty interacting invariants, scored by a hidden executable suite), a specification *inlined in the prompt* added nothing over direct generation, whereas a specification authored as a separate artifact that *governs a distinct generation step* nearly doubled a weaker model's pass rate (23.8% → 45.0%). This is the framework's actual mechanism, and it is where the benefit appears. The effect is a strong trend, not yet significant at our sample size (p ≈ 0.18).

- **Study C (effort and reliability).** On a large, edge-case-heavy feature (twenty-six invariants), specification discipline reached comparable correctness with roughly half the developer effort of iterative "vibe coding" (about two turns versus five). We report the reliability picture honestly as mixed on weak models, and we explicitly do *not* claim that specification discipline makes generation reliable.

## How we addressed the specific prior concerns

1. **"The experiment validated a smaller claim than the framework makes; the spec-vs-deliberation confound is uncontrolled."** Addressed directly by Study A, which adds the chain-of-thought arm and reports the confound's effect honestly.

2. **"The headline number was attributed to the framework but came from prompt phrasing."** The abstract, contributions, evaluation intro, and conclusion no longer make that attribution. The conclusion no longer claims a statistically significant 47%→97% effect.

3. **"Pseudo-replication inflated significance; the instrument was a regex."** We now analyze at the task level with paired tests, report effects as directional and mostly non-significant, and for Studies B and C we score with *executable* acceptance tests rather than pattern matching. Every checker is validated against a known-correct reference (full score) and a known-naive reference (partial score) before use.

4. **"Drift detection / the review gate are untested."** We are explicit that the studies test specification *delivery* and *effort*, not the full review-gate/drift/reconciliation loop, which remains a proposal evaluated qualitatively in the case study. Threats to Validity (Section VI) states this, and Future Work scopes the experiments needed to test the full loop.

5. **Internal disclosure.** During development we found and fixed an import-isolation defect in our scorer that under-counted generated packages using lazy submodule imports. We re-scored the affected studies; the headline results were unchanged. We disclose this in Section VI.1.

## What we claim, and what we do not

We claim, as preliminary and directional results, that (a) the delivery mode of a specification matters more than its mere presence, (b) specification discipline is more effort-efficient than iterative prompting at comparable correctness, and (c) naive "specify-first" gains are largely a deliberation effect. We do **not** claim that specification prompting dramatically improves code quality on its own, or that it makes generation reliable on weak models. Model strength is the dominant confound in our setting: frontier models saturate our tasks while free-tier models are unstable, so the band in which an approach effect is cleanly measurable is narrow. Establishing the strongest effects as significant will require paid mid-strength models, larger samples, and a faithful implementation of the full review gate; we state this in Future Work.

All harnesses, generated artifacts, per-case logs, and analysis scripts are provided so that every result can be reproduced and re-scored.

## Additional revisions for transparency

In response to a further review pass we made the empirical section harder to misread:

- **Explicit sample sizes.** Section IV.5 and Table III now state, for each study, the exact models, number of tasks, and samples per arm (Study A: 2 models × 10 task families × 5 samples; Study B: 2 models × 1 task × 4 samples; Study C: 2 models × 1 task × 3 samples). We name the models used.
- **Single-task scope is stated plainly.** Studies B and C each use one task and are labeled case-level evidence, not general estimates.
- **We disclose a confound in Study B.** The staged arm runs the model twice while the one-shot arm runs it once, so part of the staged gain may come from a second pass rather than from the specification's governing role. We call out a two-pass-without-specification control as necessary follow-up rather than implying the delivery-mode effect is fully isolated.
- **We removed a "comparable correctness" framing in Study C.** Both approaches were comparably *unreliable* on free-tier models (roughly 37–53% of invariants unmet); the only defensible reading is about effort at equal outcomes, and we say so.
- **We reconciled the Discussion with the evidence.** The drift comparison is described as human review against the baseline, not as an automated tool, consistent with the fact that the studies do not evaluate the automated loop.
