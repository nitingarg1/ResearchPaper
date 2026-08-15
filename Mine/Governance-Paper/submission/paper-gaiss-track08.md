# Specifications as Governance Artifacts: Human–AI Collaboration and Oversight for AI-Generated Code

**[Author Name]**
**[Institution / Organization]**
**[email@domain]**

---

## Abstract

AI coding assistants now write a large share of production software, and they write it fast. This shifts the work of software engineering from writing code to *governing* it: deciding who is accountable for AI-generated behavior, how divergence from intent is detected, and how humans and models divide the labor of oversight. Most teams lack a structured answer, and AI-generated code reaches production carrying security defects, functional bugs, and gradual drift from intended behavior. This paper presents a specification-driven governance framework that treats the specification as the primary *governance artifact* and the shared contract for human–AI collaboration. The framework adds a specification review gate that mirrors the high-level and low-level design reviews mature teams already trust; it then treats the approved specification, high-level design (HLD), and low-level design (LLD) as an explicit, auditable baseline against which generated code is checked for drift, and it routes every flagged drift to a human for reconciliation. We make the collaboration structure concrete: we define the reviewer, author, model, and reconciler roles as a responsibility assignment (RACI) and specify the audit trail the baseline produces, and we align the framework to recognized AI-governance guidance (NIST AI RMF, ISO/IEC 42001, and the EU AI Act's high-risk obligations). We evaluate the framework with a controlled human study of five reviewers performing baseline-anchored versus code-only drift review on real AI-generated services, complemented by controlled model studies and a case study. The human study reports an honest trade-off rather than a simple win: an approved specification did **not** increase the raw number of drifts reviewers caught, but it significantly changed the *character* of oversight—reviewers cited the exact violated contract, reported higher confidence (4.2 vs 3.4 on a five-point scale), and unanimously judged baseline review more effective—at a significant effort cost (roughly 48 vs 27 minutes per review, p = 0.043). Controlled model studies further find that the *delivery mode* of a specification matters more than its presence, and that naive "specify-first" prompting gains are largely a deliberation effect. We report all results as preliminary and directional, are explicit about where they hold, and release an anonymized artifact with every harness, generation, response sheet, and analysis script.

*Keywords—human–AI collaboration, AI governance, accountability, audit trails, specification-driven development, AI-assisted software engineering, oversight, code generation, large language models*

---

## I. Introduction

### 1.1 Motivation: from writing code to governing it

AI coding assistants have moved from novelty to infrastructure. Tools built on large language models now generate code across the full software development lifecycle, and surveys report broad adoption across the industry [1], [2]. These tools speed up routine coding work and take on tasks that once took hours of developer time. The productivity story is real, and it explains why adoption has been so fast.

The governance story is harder. Controlled studies report large productivity gains on well-scoped tasks, yet the same work documents slowdowns and quality concerns under real conditions [3]. The tools often generate correct code, but they also generate code that compiles and runs while it hides defects [4], [5]. When that code ships, a socio-technical question follows that is not primarily about model capability: *who is accountable for the behavior, how is divergence from intent detected, and how do humans and models divide the work of oversight?* This paper addresses that question.

### 1.2 Problem statement: a governance and accountability gap

The core problem is a governance gap. AI assistants increase the volume of code, but they do not increase our confidence that the code is correct, secure, or aligned with intent. The bottleneck moves from writing to verification, and verification is slow. Empirical studies of real projects show the consequences: security weaknesses appear in AI-generated code committed to production repositories [6]; bugs cluster in familiar patterns, including hallucinated objects and misused interfaces [7], [8]; and over many iterations, generated code drifts away from intended behavior.

Existing practice treats this gap mainly at the point of output. Teams review what the model produces and add checks after generation. This approach is necessary but costly, and it scales poorly as code volume grows. More importantly for a socio-technical account, output-only review leaves the *collaboration* undefined: there is no shared artifact that says what the code is supposed to do, so a reviewer must reconstruct intent, cannot cleanly attribute a defect to a violated requirement, and cannot easily hand accountability to a named role. No widely adopted framework treats the specification itself as the enforceable control layer and the shared human–AI contract across the lifecycle. That is the gap we close.

### 1.3 Research questions

This paper asks two linked questions:

> **RQ1 (Governance).** How can a specification-driven framework structure human–AI collaboration so that AI-generated code is governed—detectably drifted, accountably owned, and auditable—across the lifecycle?
>
> **RQ2 (Oversight in practice).** When humans review AI-generated code against an approved specification baseline versus reviewing the code alone, how does the baseline change what reviewers catch, how confident and aligned they are, and what it costs?

RQ1 concerns the mechanism and its fit to established governance guidance. RQ2 tests the human side of the mechanism empirically.

### 1.4 Contributions

We make five contributions.

**First**, we propose a specification-driven governance framework that maps specification artifacts to concrete lifecycle control points, with a specification review gate modeled on the HLD and LLD reviews mature teams already run. We review the input before we audit the output.

**Second**, we make the human–AI collaboration explicit. We define the author, reviewer, model, and reconciler roles as a responsibility assignment (RACI) and specify the audit trail that the approved baseline and drift log produce—turning "human-in-the-loop" from a diagram box into a named, accountable structure.

**Third**, we align the framework to recognized AI-governance guidance—the NIST AI Risk Management Framework, ISO/IEC 42001, and the EU AI Act's high-risk obligations—so that its control points map to obligations organizations already face.

**Fourth**, we present a risk taxonomy that connects AI-code failure modes to the governance gaps they exploit and to the control points that address them.

**Fifth**, we evaluate the framework with a controlled *human* study of specification-anchored versus code-only drift review, complemented by controlled model studies and a case study, and we report an honest trade-off rather than a simple win.

### 1.5 Paper organization

Section II reviews specification-driven development, evidence on AI-code quality, AI-governance frameworks and standards, and human–AI collaboration, and positions our work. Section III presents the framework, the collaboration roles, the audit trail, and the standards mapping. Section IV presents the risk taxonomy. Section V presents the human study; Section VI the supporting model studies and case study. Section VII discusses implications, Section VIII states threats to validity, and Section IX concludes.

---

## II. Related Work

We organize related work into five parts: specification-driven development; the quality and reliability of AI-generated code; governance frameworks; standards for AI governance; and human–AI collaboration. We then position our contribution.

### 2.1 Specification-driven development

Specification-driven development inverts the traditional workflow: it treats the specification as the source of truth and code as a generated or verified secondary artifact. Piskala surveys this approach for the era of AI coding assistants and defines three levels of specification rigor, from spec-first to spec-anchored to spec-as-source [9]. Marri extends the idea into security by embedding non-negotiable principles—derived from the CWE and MITRE Top 25—into a versioned, machine-readable constitution, and reports a 73% reduction in security defects in a self-reported banking case study [10]; we treat this as a motivating data point rather than established fact. Our framework generalizes the premise beyond security to functional correctness and behavioral drift, and, distinctively, treats the specification as the *shared contract that structures human–AI collaboration*, not only as a constraint on generation.

### 2.2 Quality and reliability of AI-generated code

A growing body of empirical work measures how well AI assistants generate code, and the results justify a governance response. Li et al. evaluate five tools across five languages and 65,325 suggestions, reporting limited functional correctness and pervasive code smells [4]. Kharma et al. study generated code across four languages and five model families and find recurring memory-safety issues, hard-coded secrets, and cryptographic misuse [5]. Molison et al. find meaningful maintainability and reliability gaps between AI-generated and human-written code [11]; Sun et al., using ISO/IEC 25010, report that gains in one quality dimension often cost another [12]; and Wadhwa et al. show automated revision still needs a ranking step to avoid unintended functional changes [13]. Failure-mode studies sharpen the picture: Tambon et al. catalog recurring bugs including hallucinated objects [7]; Zhang et al. trace hallucination phenomena and mitigations [8]; and Fu et al. document Copilot-generated security weaknesses reaching production repositories [6]. These supply the failure categories our taxonomy organizes.

### 2.3 Governance frameworks for AI-assisted development

Several recent frameworks respond to these risks. Navneet and Chandra propose SAFE-AI, emphasizing safety, auditability, feedback, and explainability, with a taxonomy of AI behaviors [14]. Lyashkevych et al. map LLM-specific risks across eight lifecycle stages [15], which we draw on. Taldenko proposes a five-phase Engineering Control and Verification Model assigning responsibility to toolchains and engineers at each stage [16]. Alenezi argues software engineering should reorganize around orchestration, verification, and human-AI collaboration [17]. Sonkin and Tudose add context discovery, self-healing, rollback, and standard enforcement to end-to-end generation [18]. The closest work, Farrag, defines the Productivity-Reliability Paradox and a Specification Governance Model grounded in Transaction Cost Economics, arguing that specification discipline—not model capability—is the binding constraint on dependability [3]. We agree and build on it, but ground governance in established review practice and make the human collaboration structure explicit and measured.

### 2.4 Standards for AI governance

Organizations deploying AI increasingly face concrete governance obligations. The NIST AI Risk Management Framework organizes practice into Govern, Map, Measure, and Manage functions [19]. ISO/IEC 42001 specifies requirements for an AI management system, including documented controls and audit trails [20]. The EU AI Act imposes obligations on high-risk systems, including risk management, record-keeping, human oversight, and traceability [21]. Prior software-engineering governance frameworks rarely connect their mechanisms to these obligations. We map our control points to them in Section 3.5, which is directly useful to practitioners who must demonstrate compliance.

### 2.5 Human–AI collaboration and oversight

A parallel literature studies how people work with automated and AI systems. Classic work on trust in automation shows that appropriate reliance depends on transparency and calibrated confidence, and that both over- and under-reliance harm outcomes [22]. Work on human oversight of AI stresses that "meaningful" oversight requires that a human can understand, contest, and override system behavior—not merely be nominally "in the loop" [23]. Our contribution to this thread is empirical and specific: we measure how providing an approved specification as a shared contract changes reviewers' drift-detection behavior, confidence, agreement, and effort when overseeing AI-generated code.

### 2.6 Positioning and gap

Our framework shares a goal with prior governance work but differs in where it places control and how it treats the human. We ground governance in the HLD/LLD reviews practitioners already run, giving an adoption path they recognize. We make the specification an operational, auditable control point and the shared contract for collaboration, define the roles as a RACI, and align the control points to NIST, ISO/IEC 42001, and the EU AI Act. Finally, and unlike the surveyed frameworks, we *measure the human side* of the loop directly. To our knowledge, no prior framework combines a closely reviewed specification, a document-versus-code drift check, human-in-the-loop reconciliation, an explicit accountability structure, a standards mapping, and a controlled human study of the review activity itself. That combination is the gap we close.

---

## III. The Governance Framework

This section presents the framework, its lifecycle control points, the human–AI collaboration structure (roles and audit trail), and the mapping to governance standards.

### 3.1 Design principles

The framework rests on one idea: the specification is the governance artifact, and every control point derives its authority from it. We treat AI code generation as a capable but unchecked activity and surround it with controls that mirror the reviews teams already trust. Three principles guide the design. **Govern the input before the output:** a reviewed specification is cheaper to fix than generated code, so the heaviest review moves there. **Make the baseline explicit and auditable:** the approved specification, HLD, and LLD form a single reference baseline, and every later check—and every accountability decision—refers to it. **Keep a human in the loop for judgment, not volume:** automation flags drift, but a named human decides what is correct.

### 3.2 Lifecycle control points

The framework defines five control points, each producing an artifact the next consumes. **(1) Specification authoring:** the team writes the specification, HLD, and LLD before any code is generated. **(2) Specification review gate:** reviewers examine these documents closely and approve them as the baseline. **(3) Guided generation:** the model generates code from the approved documents. **(4) Drift detection:** the generated code is compared against the baseline and any divergence is flagged. **(5) Reconciliation:** a human resolves each flagged drift, and the team updates either the code or the documents. Figure 1 shows the flow.

*[Figure 1: Reference flow of the framework. The approved specification, HLD, and LLD form the baseline that governs generation, drift detection, and reconciliation; a flagged drift routes to a human who either corrects the code or updates the documents and re-approves the baseline.]*

### 3.3 The specification review gate

The gate is the framework's centerpiece and its move to govern where it helps most. Mature teams already run formal HLD and LLD reviews before they build, catching design defects while they are cheap to fix. We apply the same discipline to the specification that drives AI generation. The team prepares the specification with the HLD and LLD; reviewers examine the documents for completeness, clear interfaces, explicit constraints, and testable behavior; and they resolve ambiguity *before* generation, because ambiguity in the specification becomes a defect in the code. The gate approves the documents only when they are clear enough to act as a baseline. As our model studies (Section VI) show, the benefit depends on how the specification is supplied: a reviewed specification that governs a separate generation step helps, whereas a specification merely placed inside a prompt does not.

### 3.4 Human–AI collaboration: roles and audit trail

A governance framework must say *who is accountable for what*. We make the collaboration explicit with a responsibility assignment. Table I defines the roles across the five control points using RACI (Responsible, Accountable, Consulted, Informed). The model is Responsible for generation but never Accountable; accountability always rests with a human role. This is the operational meaning of "meaningful human oversight" [23]: a named person can understand, contest, and override the model's output at defined points.

**Table I. Responsibility assignment (RACI) across control points. A = accountable, R = responsible, C = consulted, I = informed.**

| Control point | Spec author | Reviewer | Model (AI) | Reconciler | Product owner |
|---|---|---|---|---|---|
| Specification authoring | R | C | C | I | A |
| Specification review gate | C | R | I | I | A |
| Guided generation | I | I | R | I | A |
| Drift detection | I | R | C | C | A |
| Reconciliation | C | C | I | R | A |

The framework also produces an **audit trail** as a by-product of its normal operation, which is precisely what record-keeping obligations require. The retained, versioned artifacts are: (i) the approved baseline (specification + HLD + LLD) with its approver and timestamp; (ii) the generation record linking a build to the baseline version and model used; (iii) the drift log, listing each flagged divergence with the specific invariant or design clause it violates; and (iv) the reconciliation record, stating for each drift whether the code or the document was changed, by whom, and why. Together these make each AI-generated behavior traceable to an approved requirement and an accountable human decision.

### 3.5 Alignment to governance standards

Because the framework produces an explicit baseline, drift log, reconciliation record, and role assignment, its control points map naturally onto recognized AI-governance guidance. Table II gives the mapping. This is not a compliance claim; it shows that the framework's mechanisms are the same evidence these regimes ask organizations to produce.

**Table II. Mapping framework control points to governance guidance.**

| Framework element | NIST AI RMF [19] | ISO/IEC 42001 [20] | EU AI Act (high-risk) [21] |
|---|---|---|---|
| Specification review gate | Map, Govern | Documented AI controls | Risk management; technical documentation |
| Explicit baseline + versioning | Govern | Records control | Record-keeping; traceability |
| Drift detection | Measure | Performance evaluation | Accuracy/robustness monitoring |
| Human reconciliation (RACI) | Govern, Manage | Roles & responsibilities | Human oversight |
| Audit trail | Manage | Documented information | Logging & traceability |

---

## IV. Risk Taxonomy

The framework targets specific failures, organized in a risk taxonomy. Table III maps each failure mode to the governance gap it exploits and the control point that addresses it. We derive failure modes from the empirical studies in Section II [6], [7], [8] and map them to lifecycle stages in the manner of Lyashkevych et al. [15].

**Table III. Risk taxonomy: AI-code failure modes, governance gaps, and control points.**

| Failure mode | Governance gap exploited | Control point |
|---|---|---|
| Specification ambiguity | No review of the input before generation | Specification review gate (3.3) |
| Hallucinated object or API [7], [8] | No baseline to compare generated code against | Drift detection (3.4) |
| Missing or weak security control [6] | Security intent absent from the reviewed baseline | Review gate (3.3) + drift detection |
| Changed data contract or interface | No check that code matches the agreed design | Drift detection (3.4) |
| Behavioral drift across iterations [12] | No authoritative source of truth for intent | Reconciliation (3.5) |
| Unintended functional change during revision [13] | Automated fixes applied without human judgment | Human reconciliation (3.5) |

The review gate removes ambiguity and encodes intent, drift detection catches divergence from that intent, and reconciliation resolves it while keeping the baseline the final word—each failure mode meeting a control point designed to catch it.

---

## V. Human Study: Oversight With and Without a Baseline

The framework's central human act is *drift review*: a person judges whether AI-generated code diverges from the agreed design. RQ2 asks what an approved specification baseline actually does for that act. We test it directly.

### 5.1 Design

Five reviewers (3–10 years' experience) each performed two independent reviews of real AI-generated banking services in a within-subject, counterbalanced 2×2 design. In the **Baseline** condition a reviewer received the approved specification, HLD, and LLD and reviewed the code against it. In the **Code-only** condition the reviewer received only the public API and judged whether the code was a correct implementation. Each reviewer did one Baseline and one Code-only review, and each service appeared in both conditions across the pool, removing "this reviewer is just better" and "this service is just easier" as confounds. Reviewers worked alone, without running the code, using an AI assistant, or searching the web, so the study measures *human* review. They logged every drift found (with the violated rule and location), start and end time, and a five-point self-confidence rating.

The two services are real generations from our model studies (Section VI): Service A is a 1,040-line, multi-file build with a cluster of transfer defects; Service B is a smaller build with limit- and statement-related defects. Ground truth was established by adjudicating every distinct reviewer claim against the source code, yielding 11 verified drifts in Service A and 10 in Service B. We adjudicate against the code rather than only an executable suite because reviewers correctly identified real defects the suite did not exercise (for example, a transfer path that charges the credited account's daily-withdrawal limit); counting those as false positives would have understated true review performance. Recall is the fraction of a service's adjudicated drifts a reviewer reported. We report paired (per-reviewer) comparisons using the Wilcoxon signed-rank test.

### 5.2 Results

The headline is an honest trade-off, summarized in Table IV.

**Table IV. Human study: Baseline vs Code-only drift review (5 reviewers, within-subject). Paired Wilcoxon per reviewer.**

| Measure | Baseline | Code-only | Δ (B−C) | p |
|---|---|---|---|---|
| Mean drift-catch recall | 0.525 | 0.518 | +0.007 | 0.69 |
| Mean drifts found | 5.6 | 5.4 | +0.2 | — |
| Mean review time (min) | 48.4 | 26.7 | +21.7 | **0.043** |
| Mean self-confidence (1–5) | 4.2 | 3.4 | +0.8 | 0.068 |

**Recall did not improve.** Reviewers caught statistically indistinguishable numbers of drifts with and without the baseline (0.525 vs 0.518, p = 0.69). We state this plainly because it refutes the intuitive claim that a specification makes reviewers catch more bugs; on this task it did not.

**What the baseline changed was the character of oversight, not its yield.** Three effects, consistent across reviewers, show this. First, **attribution and role clarity:** Baseline reviewers cited the exact violated clause—naming the idempotency rule (LLD §3.1) or the atomicity requirement—whereas Code-only reviewers, lacking a contract, filed the *same* real defects under a generic "other" label and repeatedly hedged that they "could not tell whether the behavior was intended." The specification converted intuition into a citable, ownable finding. Second, **confidence:** Baseline reviewers were more confident that they had found the important drift (4.2 vs 3.4, p = 0.068, near-significant at n = 5). Third, **effort:** the baseline cost significantly more time—about 48 versus 27 minutes per review (p = 0.043)—because reviewers walked the invariant list method by method. Every reviewer, unprompted, judged the Baseline condition "more effective" and described Code-only as "guessing intent."

Inter-rater agreement (Fleiss' κ over the canonical drift set) was moderate and mixed across the small per-condition subgroups (κ from 0.20 to 0.63), too noisy at n = 2–3 per cell to support a claim in either direction; we report it for completeness rather than as evidence.

### 5.3 Interpretation

For a governance and oversight audience, the null on recall is the important honest finding, and the trade-off around it is the contribution. A specification baseline did not turn reviewers into better bug-finders; it turned drift review into a **contract-anchored, higher-confidence, attributable activity with a clear accountability trail—at a measurable time cost.** That is precisely the behavior an oversight regime wants: not merely more findings, but findings a named reviewer can tie to an approved requirement, defend, and hand off. It also names the cost honestly, so teams can decide where the accountability gain is worth the extra minutes. Section VII draws out when that trade is favorable.

---

## VI. Supporting Studies

The human study probes the oversight act; two further lines of evidence probe the generation side of the framework and illustrate the end-to-end loop.

### 6.1 Controlled model studies

We ran controlled studies on how a specification should be *delivered* to a model, using a held-out design in which the scored quality criteria appear in no prompt and a validated executable checker scores each generation. Full harnesses and per-case logs are in the artifact.

**Delivery mode matters more than presence.** On a large in-memory banking service with twenty interacting invariants, three arms shared the same task: direct generation; a one-shot arm asking for "a specification, then code" in one prompt; and a staged arm that first authored a specification document and then, in a fresh generation, implemented from it. On a strong model all arms saturated; on a weaker model with headroom the one-shot spec arm was indistinguishable from direct generation (both 23.8%), while the staged arm nearly doubled the pass rate to 45.0% and halved the rate of builds that failed to assemble. Asking for a specification *inside* the prompt added nothing; treating the specification as a separate governing artifact that a distinct step executes is what helped (a strong trend, p ≈ 0.18 at n = 4; a second-pass confound remains, noted in Section VIII). This is the framework's mechanism in miniature and motivates treating the specification as an artifact, not prompt text.

**Naive "specify-first" gains are largely deliberation.** On ten single-function task families across two strong assistants, a spec-first prompt improved a held-out robustness criterion, but a chain-of-thought arm that reasoned about edge cases *without* writing a specification captured almost all of the gain (e.g., 59% → 95% chain-of-thought → 92% spec-first on one model; the spec-vs-CoT difference was not significant, p ≈ 0.28–0.32). Claims that specification prompting dramatically improves code quality should control for reasoning or they overstate the specification's role.

**Effort.** On a twenty-six-invariant, edge-case-heavy payroll feature built two ways on free-tier models, specification discipline reached the same (here, comparably unreliable) outcome as iterative "vibe coding" in far less effort—about two turns versus five and roughly half the wall-clock time. On these weak models neither approach was reliable; the defensible reading is about effort at equal outcomes, not a reliability claim.

### 6.2 Case study

To show the loop end to end, we applied the framework to a premium-payment microservice for an insurance platform. During the review gate, reviewers resolved two problems before any code existed: an ambiguous duplicate-payment behavior (fixed by an explicit idempotency rule) and a missing audit field required for every financial transaction (added to the data contract). After guided generation, drift detection flagged two divergences that *passed the model's own generated tests*—a missing idempotency check that double-applied payments, and an omitted audit field—each routed to a human who corrected the code. An unconstrained run of the same service carried both defects plus a weaker policy check into the candidate code, caught by nothing until late review. The case study is illustrative and author-conducted; we treat it as a mechanism demonstration, not evidence, and note the bias in Section VIII.

---

## VII. Discussion

### 7.1 Implications for governance and collaboration

The framework reframes where governance belongs and who does it. Most current practice reviews model output, which grows costly as code volume rises [6], [16]; we move the heavy review to the specification, turning governance from a per-output into a per-specification cost that scales better. More importantly for a socio-technical account, the framework gives the human–AI collaboration a *structure*: a shared contract (the baseline), named roles (Table I), a divergence signal (drift detection), and an audit trail. Our human study shows what that structure buys in practice—not more bugs caught, but oversight that is contract-anchored, more confident, and attributable, at a real time cost. This is a more honest and, we argue, more useful claim for practitioners than a raw detection-rate improvement: it tells them the specification's value in review is about *accountability and calibration*, and it tells them the price.

### 7.2 When the framework applies

The framework is not free, and it does not fit every project. The review gate adds upfront effort, and our human study shows drift review against a baseline itself costs more time. That cost pays off when correctness, auditability, and clear accountability matter enough to justify it—regulated, high-stakes, or long-lived systems such as finance, insurance, and healthcare, which also face the standards obligations of Section 3.5. It fits less well for exploratory or throwaway work. Our model studies add a targeting rule: the generation-side benefit of a governing specification is largest for complex, multi-constraint work built by capable-but-imperfect models, and smallest for trivial tasks or models that already saturate the task. Teams should match the level of governance to the stakes and the complexity of the work.

### 7.3 Future work

Two directions follow. First, extend the specification into a durable source of truth after check-in, keeping intent and implementation aligned during maintenance, migration, and deprecation—this needs longitudinal study. Second, automate and scale the measurement: automate parts of the drift comparison (e.g., checking code against the data contracts and state machine in the LLD), and broaden the human study to more reviewers, tasks, and domains, with paid mid-strength models and enough samples to move the confidence and agreement effects from directional to established. A faithful, larger replication of the review gate with independent reviewers is the most valuable next step.

---

## VIII. Threats to Validity

**Construct.** For the human study we measure oversight by adjudicated drift recall, review time, and self-confidence; recall depends on the adjudicated ground truth, which we established by inspecting the source rather than trusting a single executable suite, precisely because the suite missed real drifts. Self-confidence is a subjective proxy for calibration. Inter-rater agreement is reported but under-powered. For the model studies, executable acceptance tests are a strong construct; we validated every checker against known-correct and known-naive references and corrected an import-isolation scoring bug before drawing conclusions.

**Internal.** The human study's within-subject counterbalancing removes reviewer- and service-level confounds for the Baseline-vs-Code-only contrast, and the scored criteria appear in no prompt in the model studies. The case study is a single author-conducted walkthrough and cannot rule out author bias; we treat it as illustrative only. The staged-vs-one-shot model result carries a second-pass confound (the staged arm runs the model twice), which a two-pass control without a specification should isolate.

**External.** Evidence has different reach. The human study uses five reviewers on two services in one domain, so its effects—especially the confidence and agreement trends—are directional, not general; the clearest result, the effort cost, is significant but on one task family. The model studies span single-function tasks, a twenty-invariant service, and a twenty-six-invariant feature across frontier and free-tier models, but sample sizes are small and model strength is a dominant confound (strong models saturate, free-tier models are unstable). We therefore present the framework's premise—that a reviewed specification governing generation and anchoring review improves the *governance* of AI-assisted engineering—as supported in a specific, bounded form, and are explicit about the boundaries. Broader studies with more reviewers, domains, paid mid-strength models, and a faithful full review gate are needed for general claims. All materials are released in an anonymized artifact for replication.

**Ethics and responsible handling.** The study evaluates an engineering artifact, not the reviewers; no sensitive personal data was collected. The generated services are synthetic. The framework is defensive: it aims to reduce the risk of AI-generated defects reaching production, and its audit trail supports responsible disclosure and accountability rather than offensive use.

---

## IX. Conclusion

AI coding assistants have made code abundant and made governance—not writing—the new bottleneck. The open question is socio-technical: who is accountable for AI-generated behavior, how is drift from intent detected, and how do humans and models share oversight. We presented a specification-driven governance framework that answers it by treating the specification as the governance artifact and the shared human–AI contract. The framework adds a specification review gate modeled on the HLD and LLD reviews teams already trust, compares generated code against the approved baseline, flags drift, and routes each drift to a named human for reconciliation. We made the collaboration explicit with a RACI and an audit trail and aligned the control points to the NIST AI RMF, ISO/IEC 42001, and the EU AI Act.

We evaluated the human side of the loop directly. In a controlled within-subject study, an approved specification did **not** increase the number of drifts reviewers caught, but it significantly changed the character of oversight: reviewers cited the exact violated contract, were more confident, and unanimously preferred baseline review—at a significant effort cost. Controlled model studies add that the *delivery mode* of a specification matters more than its presence and that naive specify-first gains are largely a deliberation effect. We report these results as preliminary and directional and are explicit about where they hold. The broader message is that specification discipline governs the dependability and accountability of AI-assisted software: when we review a clear specification, hold code accountable to it, and name who decides, we gain calibrated, auditable oversight—and we can now say honestly what it costs.

---

## References

[1] M. Alenezi and M. Akour, "AI-Driven Innovations in Software Engineering: A Review of Current Practices and Future Directions," *Applied Sciences*, vol. 15, no. 3, p. 1344, 2025.

[2] V. D. Kirova, C. S. Ku, J. R. Laracy, and T. J. Marlowe, "Software Engineering Education Must Adapt and Evolve for an LLM Environment," in *Proc. 55th ACM Tech. Symp. Computer Science Education (SIGCSE)*, 2024, doi: 10.1145/3626252.3630927.

[3] S. E. Farrag, "The Productivity-Reliability Paradox: Specification-Driven Governance for AI-Augmented Software Development," arXiv preprint arXiv:2605.01160, 2026.

[4] R. Li, R. Mo, Y. Zeng, Z. Liu, Z. Li, and Y. Ma, "A Multi-Dimensional Quality Evaluation of Code Generated by LLM-Based Tools Across Multiple Programming Languages," *ACM Trans. Software Engineering and Methodology*, 2026, doi: 10.1145/3800582.

[5] M. F. Kharma, S. Choi, M. Alkhanafseh, and D. Mohaisen, "Security and Quality in LLM-Generated Code: A Multi-Language, Multi-Model Analysis," *IEEE Trans. Dependable and Secure Computing*, 2026.

[6] Y. Fu, P. Liang, A. Tahir, Z. Li, M. Shahin, and J. Yu, "Security Weaknesses of Copilot-Generated Code in GitHub Projects: An Empirical Study," *ACM Trans. Software Engineering and Methodology*, 2025, doi: 10.1145/3716848.

[7] F. Tambon, A. Moradi-Dakhel, A. Nikanjam, F. Khomh, M. C. Desmarais, and G. Antoniol, "Bugs in Large Language Models Generated Code: An Empirical Study," *Empirical Software Engineering*, vol. 30, 2025, doi: 10.1007/s10664-025-10614-4.

[8] Z. Zhang, C. Wang, Y. Wang, E. Shi, and Y. Ma, "LLM Hallucinations in Practical Code Generation: Phenomena, Mechanism, and Mitigation," *Proc. ACM on Software Engineering*, 2025, doi: 10.1145/3728894.

[9] D. B. Piskala, "Spec-Driven Development: From Code to Contract in the Age of AI Coding Assistants," arXiv preprint arXiv:2602.00180, 2026.

[10] S. R. Marri, "Constitutional Spec-Driven Development: Enforcing Security by Construction in AI-Assisted Code Generation," arXiv preprint arXiv:2602.02584, 2026.

[11] A. Santa Molison, M. Moraes, G. Melo, and F. Santos, "Is LLM-Generated Code More Maintainable and Reliable Than Human-Written Code?," in *Proc. ACM/IEEE Int. Symp. Empirical Software Engineering and Measurement (ESEM)*, 2025.

[12] X. Sun, D. Ståhl, K. Sandahl, and C. Kessler, "Quality Assurance of LLM-Generated Code: Addressing Non-Functional Quality Characteristics," arXiv preprint arXiv:2511.10271, 2025.

[13] N. Wadhwa, J. Pradhan, A. Sonwane, S. P. Sahu, N. Natarajan, A. Kanade, and S. Parthasarathy, "CORE: Resolving Code Quality Issues Using LLMs," *Proc. ACM on Software Engineering*, vol. 1, no. FSE, 2024, doi: 10.1145/3643762.

[14] S. K. Navneet and J. Chandra, "Rethinking Autonomy: Preventing Failures in AI-Driven Software Engineering," arXiv preprint arXiv:2508.11824, 2025.

[15] M. Y. Lyashkevych, V. Y. Lyashkevych, and R. Y. Shuvar, "Security and Other Risks Related to LLM-Based Software Development," *Ukrainian Journal of Information Technology*, vol. 7, no. 1, 2025.

[16] I. Taldenko, "Human-in-the-Loop Governance for LLM-Generated Code: An Engineering Control, Accountability, and Verification Model in AI-Augmented Software Development," *EJSMT*, 2026.

[17] M. Alenezi, "Rethinking Software Engineering for Agentic AI Systems," arXiv preprint arXiv:2604.10599, 2026.

[18] V. Sonkin and C. Tudose, "Beyond Snippet Assistance: A Workflow-Centric Framework for End-to-End AI-Driven Code Generation," *Computers*, vol. 14, no. 3, p. 94, 2025.

[19] National Institute of Standards and Technology, "Artificial Intelligence Risk Management Framework (AI RMF 1.0)," NIST AI 100-1, 2023, doi: 10.6028/NIST.AI.100-1.

[20] International Organization for Standardization, "ISO/IEC 42001:2023 — Information technology — Artificial intelligence — Management system," 2023.

[21] European Parliament and Council, "Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act)," *Official Journal of the European Union*, 2024.

[22] J. D. Lee and K. A. See, "Trust in Automation: Designing for Appropriate Reliance," *Human Factors*, vol. 46, no. 1, pp. 50–80, 2004, doi: 10.1518/hfes.46.1.50_30392.

[23] B. Green, "The Flaws of Policies Requiring Human Oversight of Government Algorithms," *Computer Law & Security Review*, vol. 45, 2022, doi: 10.1016/j.clsr.2022.105681.

---

*Anonymized artifact (harnesses, generations, human-study response sheets, adjudication, and analysis scripts) available at: [ANONYMIZED-ARTIFACT-LINK — withheld for double-blind review].*
