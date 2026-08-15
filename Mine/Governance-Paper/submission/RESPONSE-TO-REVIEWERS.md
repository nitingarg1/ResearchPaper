# Response to Reviewers

**Submission 6222 — "Specifications as Governance Artifacts: Human–AI Collaboration and Oversight for AI-Generated Code"**

We thank both reviewers for the careful reading and constructive feedback. Both recommended *accept with minor revisions*, and we have addressed every point in the revised paper. Below we respond to each comment individually and indicate where the change appears. Reviewer wording is quoted; our response and the corresponding edit follow. All changes were made within the six-page limit.

---

## Reviewer 1

> **W1. "Human study sample size (n=5) limits generalizability; threats to validity should be expanded."**

We agree and have strengthened this in three ways, taking care **not** to overstate what the small panel supports.

1. **We reframed the automated-reviewer study honestly.** It is now presented as a *conceptual convergent replication in a separate population* — not as added statistical power for the human claim. §IV-D states: *"This is a conceptual convergent replication—not added power for the human claim—checking whether the same structural pattern … reappears when the reviewer is a model rather than a person."* We are explicit that it "measures an automated reviewer, not a human, and we never conflate the two."
2. **We expanded the External-validity threat** with three bounding factors: (i) the within-subject, counterbalanced design makes each reviewer their own control, so the paired contrasts do not rely on between-subject variance a small *n* would inflate; (ii) the *n = 90* replication is a convergent check in a separate population that "adds no statistical power to the human claim"; and (iii) a larger human study is named as the primary future-work item.
3. **We disclosed the statistical resolution limit** directly in the Threats section: *"At n = 5 the paired signed-rank test bottoms out at p = 0.043, so our significant results certify a consistent direction across reviewers, not a calibrated effect size; we read them as a strong pilot signal, not confirmatory evidence."*

*Locations: §IV-D; Threats (Construct, External).*

> **W2. "Effort-cost discussion (48 vs 27 minutes) needs deeper analysis and mitigation strategies."**

Addressed in §IV-B. We now (a) analyze the cost structure — the +21 min is *recurring per-output drift-review labor*, distinct from the one-time spec-gate cost, and scales predictably with the number of invariants walked against the code surface; and (b) offer a concrete mitigation, explicitly marked as untested future work: *"a natural direction (untested here) is an LLM pre-screen that compares code against the baseline, attributes likely drifts, and—above a tunable threshold—routes them for regeneration before human review."* We ground its plausibility in our own data (models attribute at 0.67 but recall only 0.38), concluding such a pre-screen "could triage but not replace the human, who remains accountable."

*Location: §IV-B (Results).*

> **W3. "The paper needs a high-quality specification & should have comparisons with code-only review workflows & LLM-assisted review tools."**

Three sub-points, each addressed:

- **Code-only review workflows.** We clarified this comparison is the core of the study: the Code-only condition *is* today's default code-review workflow, so the within-subject design is a direct, controlled comparison against standard practice, "not against a strawman" (§IV-A).
- **LLM-assisted review tools.** We added a dedicated Related-Work discussion and two citations [24], [25]. Beyond conceptual contrast, we note our own automated-reviewer study places strong LLMs in the reviewer seat and finds the same attribution gap (0.00 without a baseline), so such tools are *complementary* — a natural fit for the pre-screen seat — not substitutes for the governance baseline.
- **High-quality specification.** We give an operational definition (§III-C): the review-gate criteria — completeness, clear interfaces, explicit constraints, and testable behavior — are the quality bar, enforced at the gate, with a failing specification revised before it can serve as the baseline.

*Locations: §IV-A; §II (new paragraph + refs [24], [25]); §III-C.*

We thank Reviewer 1 for recognizing the honest negative result and the attribution finding as governance contributions; these framings are preserved and sharpened.

---

## Reviewer 2

> **W1. "Research novelty is moderate, focusing mainly on governance integration."**

We sharpened the novel core rather than over-claiming. The contribution is not a new specification method but (a) the reframing of the specification as a *governance artifact and human–AI contract*, and (b) — to our knowledge — *among the first empirical measurements of the specification-anchored review act itself* (the attribution effect). We deliberately write "among the first," not "first," to avoid overstatement, and added this framing to the Contributions list.

*Location: §I (Contributions).*

> **W2. "Human study involves a small number of participants."**

See our response to Reviewer 1 W1: we now frame the *n = 90* replication as convergent (not power-adding) evidence, expand the External threat, disclose the p = 0.043 resolution limit, and name a larger human study as the primary future-work item. We present the human panel explicitly as "a deliberately small pilot."

*Locations: §IV-D; Threats (Construct, External); Future work.*

> **W3. "Evaluation is limited to selected case studies and scenarios."** and **"Expand experimental validation with larger-scale user studies and additional real-world applications."**

We fully agree that larger-scale user studies and additional application domains are the essential next step. In candor, the scope of a minor camera-ready revision does not allow us to run new human studies before publication; we therefore address this as honestly as we can rather than over-claim. Specifically: (a) our automated-reviewer study already extends the evidence base from 10 to 100 total reviews, providing added scale within this revision; (b) we now state the current bound explicitly in Threats (two services in one domain for the human study; three models on the same two services for the replication); and (c) we commit to a larger, multi-domain human study — more reviewers, tasks, domains, and paid mid-strength models — as the leading item of Future Work, which we would be glad to pursue as a journal extension. We also note the present design deliberately trades breadth for internal validity (within-subject, counterbalanced, adjudicated ground truth), which we believe is the right trade-off for a first controlled measurement of this effect.

*Locations: Threats (External); Future work.*

> **W4. "More comparison with existing governance frameworks would strengthen the contribution."**

Added to the Related-Work "Governance frameworks" paragraph: *"Unlike these frameworks [14]–[18], which remain conceptual or output-focused, ours is anchored in existing HLD/LLD review practice, measured in a controlled human study, and mapped to recognized standards."*

*Location: §II (Governance frameworks).*

> **W5. "Scalability and practical deployment challenges require further discussion."**

Added to the Discussion ("When it applies"), phrased as a conjecture rather than a measured result: *"we conjecture the per-specification review cost grows sub-linearly with code volume where per-output review does not; the chief deployment barriers—authoring discipline and keeping the baseline synchronized—ease as drift detection is automated."*

*Location: §VI (When it applies).*

We thank Reviewer 2 for noting the paper's alignment with NIST AI RMF, ISO/IEC 42001, and the EU AI Act; this mapping is retained.

---

## Summary of changes

| # | Reviewer | Comment | Change | Location |
|---|----------|---------|--------|----------|
| 1 | R1 W1 / R2 W2 | Sample size n=5 / threats | Reframed n=90 replication as convergent (not power) evidence; expanded External threat; disclosed p=0.043 resolution limit; "deliberately small pilot" | §IV-D; Threats |
| 2 | R1 W2 | Effort-cost analysis + mitigation | Cost-structure analysis + LLM pre-screen triage, marked untested future work | §IV-B |
| 3 | R1 W3 | Code-only / LLM tools / high-quality spec | Explicit code-only framing; new LLM-tools paragraph + [24],[25]; operational spec-quality definition | §IV-A; §II; §III-C |
| 4 | R2 W1 | Novelty | Sharpened to "among the first empirical measurements of the review act" | §I |
| 5 | R2 W3 | Evaluation scale | Honestly noted revision limits; committed to larger multi-domain study as leading future work | Threats; Future work |
| 6 | R2 W4 | Compare governance frameworks | Explicit contrast sentence | §II |
| 7 | R2 W5 | Scalability / deployment | Sub-linear cost stated as conjecture + deployment-barrier discussion | §VI |

We are grateful for the reviewers' time and believe the paper is stronger and more honest for their feedback.
