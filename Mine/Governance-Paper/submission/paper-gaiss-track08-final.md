# Specifications as Governance Artifacts: Human–AI Collaboration and Oversight for AI-Generated Code

**[Author Name]**
**[Institution / Organization]**
**[email@domain]**

---

## Abstract

AI coding assistants now write a large share of production software, and they write it fast. This shifts software engineering from writing code to *governing* it: deciding who is accountable for AI-generated behavior, how divergence from intent is detected, and how humans and models divide the labor of oversight. Most teams lack a structured answer, and AI-generated code reaches production carrying security defects, functional bugs, and behavioral drift. We present a specification-driven governance framework that treats the specification as the primary *governance artifact* and the shared contract for human–AI collaboration. The framework adds a specification review gate modeled on the high-level and low-level design (HLD/LLD) reviews teams already trust; it then treats the approved specification, HLD, and LLD as an explicit, auditable baseline against which generated code is checked for drift, routing every flagged drift to a human for reconciliation. We make the collaboration concrete—defining author, reviewer, model, and reconciler roles as a responsibility assignment (RACI) and specifying the audit trail the baseline produces—and align the control points to the NIST AI RMF, ISO/IEC 42001, and the EU AI Act. We evaluate with a controlled within-subject human study of five reviewers performing baseline-anchored versus code-only drift review on real AI-generated services, complemented by controlled model studies. The human study reports an honest trade-off: an approved specification did **not** increase the number of drifts reviewers caught, but it changed the *character* of oversight—reviewers cited the exact violated contract, were more confident (4.2 vs 3.4 of 5), and unanimously judged baseline review more effective—at a significant effort cost (≈48 vs 27 min, p = 0.043). Model studies add that the *delivery mode* of a specification matters more than its presence, and that naive "specify-first" gains are largely a deliberation effect. Results are preliminary and directional; we release an anonymized artifact with all materials.

*Keywords—human–AI collaboration, AI governance, accountability, audit trails, specification-driven development, oversight, code generation, large language models*

---

## I. Introduction

**Motivation.** AI coding assistants have moved from novelty to infrastructure, generating code across the lifecycle with broad industry adoption [1], [2]. They speed routine work, but the governance story is harder. Controlled studies report large gains yet also slowdowns and quality concerns under real conditions [3], and the tools generate code that compiles and runs while hiding defects [4], [5]. When that code ships, a socio-technical question follows that is not primarily about model capability: *who is accountable for the behavior, how is divergence from intent detected, and how do humans and models divide oversight?*

**The gap.** AI assistants increase the volume of code but not our confidence that it is correct, secure, or aligned with intent. The bottleneck moves from writing to verification. Empirical studies show the consequences: security weaknesses in AI-generated code reach production repositories [6]; bugs cluster in familiar patterns including hallucinated objects and misused interfaces [7], [8]; and generated code drifts from intended behavior over iterations. Current practice treats this at the point of output—reviewing what the model produces and adding checks after generation. This is necessary but costly, scales poorly, and leaves the *collaboration* undefined: with no shared artifact stating what the code should do, a reviewer must reconstruct intent, cannot cleanly attribute a defect to a violated requirement, and cannot hand accountability to a named role. No widely adopted framework treats the specification as the enforceable control layer and shared human–AI contract across the lifecycle. That is the gap we close.

**Research questions.**
*RQ1 (Governance):* How can a specification-driven framework structure human–AI collaboration so AI-generated code is governed—detectably drifted, accountably owned, and auditable? *RQ2 (Oversight):* When humans review AI-generated code against an approved baseline versus the code alone, how does the baseline change what reviewers catch, how confident and aligned they are, and what it costs?

**Contributions.** (1) A specification-driven governance framework mapping specification artifacts to lifecycle control points, with a review gate modeled on HLD/LLD reviews. (2) An explicit collaboration structure: author/reviewer/model/reconciler roles as a RACI, and the audit trail the baseline produces. (3) Alignment of control points to the NIST AI RMF, ISO/IEC 42001, and the EU AI Act. (4) A risk taxonomy linking AI-code failure modes to governance gaps and control points. (5) A controlled *human* study of specification-anchored versus code-only drift review, reported as an honest trade-off.

---

## II. Related Work

**Specification-driven development.** This approach treats the specification as source of truth and code as a secondary artifact. Piskala defines three levels of rigor from spec-first to spec-as-source [9]. Marri embeds security principles (CWE/MITRE Top 25) into a machine-readable constitution, reporting a 73% defect reduction in a self-reported case study [10]. We generalize beyond security to functional correctness and drift, and treat the specification as the *shared contract for human–AI collaboration*, not only a generation constraint.

**Quality of AI-generated code.** Li et al. report limited functional correctness and pervasive code smells across 65,325 suggestions [4]; Kharma et al. find memory-safety issues, hard-coded secrets, and cryptographic misuse [5]. Molison et al. find maintainability/reliability gaps [11]; Sun et al. show quality trade-offs under ISO/IEC 25010 [12]; Wadhwa et al. show automated revision needs ranking to avoid unintended changes [13]. Failure-mode studies catalog bugs and hallucinations [7], [8] and document security weaknesses reaching production [6]. These supply our taxonomy's failure categories.

**Governance frameworks.** SAFE-AI emphasizes safety, auditability, and explainability [14]; Lyashkevych et al. map LLM risks across eight lifecycle stages [15]; Taldenko proposes a five-phase control/verification model [16]; Alenezi argues for reorganizing around orchestration and human-AI collaboration [17]; Sonkin and Tudose add workflow tooling [18]. The closest work, Farrag, argues specification discipline—not model capability—is the binding constraint on dependability [3]. We agree and build on it, but ground governance in established review practice and make the human collaboration explicit and measured.

**Standards and human oversight.** Organizations face concrete obligations: the NIST AI RMF's Govern/Map/Measure/Manage functions [19], ISO/IEC 42001's AI management system with documented controls and audit trails [20], and the EU AI Act's high-risk obligations for risk management, record-keeping, and human oversight [21]. Prior SE governance frameworks rarely connect to these; we map to them in §III-E. From human factors, work on trust in automation shows appropriate reliance depends on transparency and calibrated confidence [22], and work on human oversight stresses that "meaningful" oversight requires a human who can understand, contest, and override—not merely be nominally in the loop [23]. Our contribution to this thread is empirical: we measure how a shared specification changes reviewers' drift-detection behavior, confidence, agreement, and effort.

**Positioning.** To our knowledge, no prior framework combines a closely reviewed specification, a document-versus-code drift check, human reconciliation, an explicit accountability structure (RACI + audit trail), a standards mapping, and a controlled human study of the review activity itself. That combination is our gap.

---

## III. The Governance Framework

**A. Design principles.** The specification is the governance artifact, and every control point derives authority from it. Three principles: *govern the input before the output* (a reviewed specification is cheaper to fix than generated code); *make the baseline explicit and auditable* (the approved specification, HLD, and LLD form one reference baseline that every check and accountability decision refers to); and *keep a human in the loop for judgment, not volume* (automation flags drift; a named human decides what is correct).

**B. Lifecycle control points.** Five points, each producing an artifact the next consumes: (1) *specification authoring* (write specification, HLD, LLD before code); (2) *specification review gate* (reviewers approve them as the baseline); (3) *guided generation* (the model generates from approved documents); (4) *drift detection* (compare code against the baseline, flag divergence); (5) *reconciliation* (a human resolves each drift; the team updates code or documents).

**C. The specification review gate.** The centerpiece. Mature teams run HLD/LLD reviews before building, catching design defects while cheap to fix; we apply the same discipline to the specification driving generation. Reviewers check completeness, clear interfaces, explicit constraints, and testable behavior, resolving ambiguity *before* generation because ambiguity becomes a code defect. As our model studies (§V-B) show, the benefit depends on delivery: a reviewed specification governing a separate generation step helps, whereas one merely inlined in a prompt does not.

**D. Collaboration: roles and audit trail.** A governance framework must say *who is accountable for what*. Table I defines roles across the control points via RACI. The model is Responsible for generation but never Accountable; accountability always rests with a human—the operational meaning of "meaningful oversight" [23]. The framework also produces an **audit trail** as a by-product: (i) the approved baseline with approver and timestamp; (ii) the generation record linking a build to the baseline version and model; (iii) the drift log, listing each divergence with the invariant or clause it violates; and (iv) the reconciliation record, stating for each drift whether code or document changed, by whom, and why. Each AI-generated behavior thus traces to an approved requirement and an accountable human decision.

**Table I. Responsibility assignment (RACI). A=accountable, R=responsible, C=consulted, I=informed.**

| Control point | Author | Reviewer | Model | Reconciler | Owner |
|---|---|---|---|---|---|
| Spec authoring | R | C | C | I | A |
| Review gate | C | R | I | I | A |
| Guided generation | I | I | R | I | A |
| Drift detection | I | R | C | C | A |
| Reconciliation | C | C | I | R | A |

**E. Alignment to standards.** Because the framework produces an explicit baseline, drift log, reconciliation record, and role assignment, its control points map onto recognized guidance (Table II). This is not a compliance claim; it shows the framework's mechanisms are the evidence these regimes ask organizations to produce.

**Table II. Mapping control points to governance guidance.**

| Framework element | NIST AI RMF [19] | ISO/IEC 42001 [20] | EU AI Act [21] |
|---|---|---|---|
| Review gate | Map, Govern | Documented controls | Risk mgmt; tech. documentation |
| Explicit baseline | Govern | Records control | Record-keeping; traceability |
| Drift detection | Measure | Performance eval. | Accuracy/robustness monitoring |
| Reconciliation (RACI) | Govern, Manage | Roles & responsibilities | Human oversight |
| Audit trail | Manage | Documented information | Logging & traceability |

**F. Risk taxonomy.** Table III maps failure modes (from [6], [7], [8], staged per [15]) to the governance gap each exploits and the control point that addresses it. The review gate encodes intent, drift detection catches divergence, and reconciliation resolves it while keeping the baseline authoritative.

**Table III. Failure modes, governance gaps, and control points.**

| Failure mode | Gap exploited | Control point |
|---|---|---|
| Specification ambiguity | Input unreviewed before generation | Review gate |
| Hallucinated object/API [7], [8] | No baseline to compare against | Drift detection |
| Missing/weak security control [6] | Security intent absent from baseline | Gate + drift detection |
| Changed data contract | No check code matches design | Drift detection |
| Behavioral drift across iters. [12] | No authoritative source of intent | Reconciliation |
| Unintended change in revision [13] | Fixes applied without judgment | Reconciliation |

---

## IV. Human Study: Oversight With and Without a Baseline

The framework's central human act is *drift review*—judging whether AI-generated code diverges from the agreed design. RQ2 asks what an approved baseline does for that act.

**A. Design.** Five reviewers (3–10 years' experience) each performed two independent reviews of real AI-generated banking services in a within-subject, counterbalanced 2×2 design. In the **Baseline** condition a reviewer received the approved specification, HLD, and LLD and reviewed the code against it; in the **Code-only** condition they received only the public API and judged correctness. Each reviewer did one review of each type, and each service appeared in both conditions across the pool, removing reviewer- and service-level confounds. Reviewers worked alone—no running code, no AI assistant, no web—so the study measures *human* review. They logged each drift (with violated rule and location), start/end time, and a five-point confidence rating.

The two services are real generations from §V-B: Service A is a 1,040-line multi-file build with clustered transfer defects; Service B is smaller with limit- and statement-related defects. Ground truth was established by adjudicating every distinct reviewer claim against the source code, yielding 11 verified drifts in Service A and 10 in Service B. We adjudicate against code rather than only an executable suite because reviewers correctly identified real defects the suite did not exercise (e.g., a transfer path charging the credited account's daily-withdrawal limit); counting those as false positives would understate performance. Recall is the fraction of a service's adjudicated drifts a reviewer reported. We use paired (per-reviewer) Wilcoxon tests.

**B. Results.** The headline is an honest trade-off (Table IV).

**Table IV. Baseline vs Code-only drift review (5 reviewers, within-subject; paired Wilcoxon).**

| Measure | Baseline | Code-only | Δ | p |
|---|---|---|---|---|
| Mean recall | 0.525 | 0.518 | +0.007 | 0.69 |
| Mean drifts found | 5.6 | 5.4 | +0.2 | — |
| Mean time (min) | 48.4 | 26.7 | +21.7 | **0.043** |
| Mean confidence (1–5) | 4.2 | 3.4 | +0.8 | 0.068 |

*Recall did not improve.* Reviewers caught indistinguishable numbers of drifts with and without the baseline (0.525 vs 0.518, p = 0.69). We state this plainly: it refutes the intuitive claim that a specification makes reviewers catch more bugs; on this task it did not.

*The baseline changed the character of oversight, not its yield.* Three consistent effects show this. **Attribution/role clarity:** Baseline reviewers cited the exact violated clause—naming the idempotency rule (LLD §3.1) or the atomicity requirement—whereas Code-only reviewers filed the *same* real defects under a generic "other" label and repeatedly hedged that they "could not tell whether the behavior was intended." **Confidence:** Baseline reviewers were more confident they had found the important drift (4.2 vs 3.4, p = 0.068). **Effort:** the baseline cost significantly more time—≈48 vs 27 min (p = 0.043)—because reviewers walked the invariant list method by method. Every reviewer, unprompted, judged Baseline "more effective" and Code-only "guessing intent." Inter-rater agreement (Fleiss' κ) was moderate and mixed across small subgroups (0.20–0.63), too noisy at n = 2–3 per cell to support a claim; we report it for completeness.

**C. Interpretation.** For an oversight audience, the recall null is the honest finding and the trade-off is the contribution. A specification baseline did not make reviewers better bug-finders; it turned drift review into a **contract-anchored, higher-confidence, attributable activity with a clear accountability trail—at a measurable time cost.** That is what an oversight regime wants: not merely more findings, but findings a named reviewer can tie to an approved requirement, defend, and hand off. It also names the cost honestly, so teams can judge where the accountability gain is worth the extra minutes.

---

## V. Supporting Studies

**A. Case study (mechanism).** We applied the framework to an insurance premium-payment microservice. At the review gate, reviewers resolved two problems before any code existed: an ambiguous duplicate-payment behavior (fixed by an explicit idempotency rule) and a missing mandatory audit field (added to the contract). After generation, drift detection flagged two divergences that *passed the model's own tests*—a missing idempotency check that double-applied payments, and an omitted audit field—each routed to a human for correction. An unconstrained run carried both defects plus a weaker policy check into candidate code, caught by nothing until late review. The case study is author-conducted and illustrative; we treat it as mechanism demonstration, not evidence (§VI).

**B. Controlled model studies.** Using a held-out design (scored criteria appear in no prompt; a validated executable checker scores each generation), we studied how a specification should be *delivered*. **Delivery mode matters more than presence:** on a 20-invariant banking service, a one-shot arm asking for "a specification, then code" was indistinguishable from direct generation on a weak model (both 23.8%), while a *staged* arm—authoring a specification, then implementing from it in a fresh generation—nearly doubled the pass rate to 45.0% and halved failed-to-assemble builds (trend, p ≈ 0.18, n = 4; a second-pass confound remains, §VI). This is the framework's mechanism in miniature and motivates treating the specification as an artifact, not prompt text. **Naive "specify-first" gains are largely deliberation:** across ten single-function families on two strong assistants, a chain-of-thought arm that reasoned without writing a specification captured almost all of the spec-first gain (e.g., 59%→95% CoT→92% spec-first; spec-vs-CoT not significant, p ≈ 0.28–0.32). Claims that specification prompting dramatically improves quality should control for reasoning. **Effort:** on a 26-invariant payroll feature on free-tier models, specification discipline reached the same (comparably unreliable) outcome as iterative "vibe coding" in ≈2 vs 5 turns and about half the wall-clock time; the defensible reading is about effort at equal outcomes, not reliability.

---

## VI. Discussion and Threats to Validity

**Implications.** Most practice reviews model output, which grows costly as volume rises [6], [16]; we move heavy review to the specification, turning governance from a per-output into a per-specification cost. More importantly, the framework gives the human–AI collaboration a *structure*—a shared contract, named roles (Table I), a divergence signal, and an audit trail. Our human study shows what that structure buys: not more bugs caught, but oversight that is contract-anchored, more confident, and attributable, at a real time cost. For practitioners this is more useful than a raw detection-rate claim: the specification's value in review is about *accountability and calibration*, and we can now state its price.

**When it applies.** The framework is not free—the review gate adds upfront effort and baseline-anchored review itself costs more time. It pays off where correctness, auditability, and clear accountability matter (regulated, high-stakes, long-lived systems such as finance, insurance, healthcare, which also face the obligations of §III-E) and fits poorly for throwaway work. Our model studies add a targeting rule: the generation-side benefit is largest for complex, multi-constraint work built by capable-but-imperfect models, and smallest for trivial tasks or models that saturate.

**Future work.** Extend the specification into a durable post-check-in source of truth (needs longitudinal study); automate parts of drift detection against the LLD's data contracts and state machine; and scale the human study to more reviewers, tasks, and paid mid-strength models to move confidence and agreement effects from directional to established.

**Threats.** *Construct:* recall depends on the adjudicated ground truth, which we set by inspecting source precisely because a single suite missed real drifts; confidence is a subjective proxy; agreement is under-powered. Model-study checkers were validated against known-correct and known-naive references, and an import-isolation scoring bug was corrected before conclusions. *Internal:* within-subject counterbalancing removes reviewer/service confounds for the Baseline-vs-Code-only contrast; the case study is a single author-conducted walkthrough (illustrative only); the staged model result carries a second-pass confound. *External:* the human study uses five reviewers on two services in one domain, so confidence and agreement effects are directional; the significant effort cost is on one task family. Model studies span three task scales across frontier and free-tier models but with small samples and model strength as a dominant confound. We present the framework's premise—that a reviewed specification governing generation and anchoring review improves the *governance* of AI-assisted engineering—as supported in a bounded form. *Ethics:* the study evaluates an artifact, not the reviewers; no sensitive data was collected; generated services are synthetic; the framework is defensive, and its audit trail supports responsible disclosure and accountability.

---

## VII. Conclusion

AI coding assistants have made code abundant and made governance—not writing—the new bottleneck, raising a socio-technical question: who is accountable for AI-generated behavior, how is drift detected, and how do humans and models share oversight. We presented a specification-driven governance framework that treats the specification as the governance artifact and the shared human–AI contract, with a review gate modeled on HLD/LLD reviews, a document-versus-code drift check, and human reconciliation—made accountable via a RACI and audit trail and aligned to the NIST AI RMF, ISO/IEC 42001, and the EU AI Act. Evaluating the human side directly, an approved specification did **not** increase drifts caught but significantly changed the character of oversight: reviewers cited the exact violated contract, were more confident, and unanimously preferred baseline review—at a significant effort cost. Model studies add that delivery mode matters more than presence and that naive specify-first gains are largely deliberation. Results are preliminary and directional. The broader message: specification discipline governs the dependability *and accountability* of AI-assisted software—reviewing a clear specification, holding code accountable to it, and naming who decides yields calibrated, auditable oversight whose cost we can now state.

---

## References

[1] M. Alenezi and M. Akour, "AI-Driven Innovations in Software Engineering: A Review of Current Practices and Future Directions," *Applied Sciences*, vol. 15, no. 3, p. 1344, 2025.

[2] V. D. Kirova et al., "Software Engineering Education Must Adapt and Evolve for an LLM Environment," in *Proc. 55th ACM Tech. Symp. CS Education (SIGCSE)*, 2024, doi: 10.1145/3626252.3630927.

[3] S. E. Farrag, "The Productivity-Reliability Paradox: Specification-Driven Governance for AI-Augmented Software Development," arXiv:2605.01160, 2026.

[4] R. Li et al., "A Multi-Dimensional Quality Evaluation of Code Generated by LLM-Based Tools Across Multiple Programming Languages," *ACM Trans. Softw. Eng. Methodol.*, 2026, doi: 10.1145/3800582.

[5] M. F. Kharma et al., "Security and Quality in LLM-Generated Code: A Multi-Language, Multi-Model Analysis," *IEEE Trans. Dependable Secure Comput.*, 2026.

[6] Y. Fu et al., "Security Weaknesses of Copilot-Generated Code in GitHub Projects: An Empirical Study," *ACM Trans. Softw. Eng. Methodol.*, 2025, doi: 10.1145/3716848.

[7] F. Tambon et al., "Bugs in Large Language Models Generated Code: An Empirical Study," *Empirical Softw. Eng.*, vol. 30, 2025, doi: 10.1007/s10664-025-10614-4.

[8] Z. Zhang et al., "LLM Hallucinations in Practical Code Generation: Phenomena, Mechanism, and Mitigation," *Proc. ACM Softw. Eng.*, 2025, doi: 10.1145/3728894.

[9] D. B. Piskala, "Spec-Driven Development: From Code to Contract in the Age of AI Coding Assistants," arXiv:2602.00180, 2026.

[10] S. R. Marri, "Constitutional Spec-Driven Development: Enforcing Security by Construction in AI-Assisted Code Generation," arXiv:2602.02584, 2026.

[11] A. Santa Molison et al., "Is LLM-Generated Code More Maintainable and Reliable Than Human-Written Code?," in *Proc. ACM/IEEE ESEM*, 2025.

[12] X. Sun et al., "Quality Assurance of LLM-Generated Code: Addressing Non-Functional Quality Characteristics," arXiv:2511.10271, 2025.

[13] N. Wadhwa et al., "CORE: Resolving Code Quality Issues Using LLMs," *Proc. ACM Softw. Eng.*, vol. 1, no. FSE, 2024, doi: 10.1145/3643762.

[14] S. K. Navneet and J. Chandra, "Rethinking Autonomy: Preventing Failures in AI-Driven Software Engineering," arXiv:2508.11824, 2025.

[15] M. Y. Lyashkevych et al., "Security and Other Risks Related to LLM-Based Software Development," *Ukrainian J. Inf. Technol.*, vol. 7, no. 1, 2025.

[16] I. Taldenko, "Human-in-the-Loop Governance for LLM-Generated Code," *EJSMT*, 2026.

[17] M. Alenezi, "Rethinking Software Engineering for Agentic AI Systems," arXiv:2604.10599, 2026.

[18] V. Sonkin and C. Tudose, "Beyond Snippet Assistance: A Workflow-Centric Framework for End-to-End AI-Driven Code Generation," *Computers*, vol. 14, no. 3, p. 94, 2025.

[19] NIST, "Artificial Intelligence Risk Management Framework (AI RMF 1.0)," NIST AI 100-1, 2023, doi: 10.6028/NIST.AI.100-1.

[20] ISO/IEC, "ISO/IEC 42001:2023 — Information technology — Artificial intelligence — Management system," 2023.

[21] European Parliament and Council, "Regulation (EU) 2024/1689 (Artificial Intelligence Act)," *Off. J. Eur. Union*, 2024.

[22] J. D. Lee and K. A. See, "Trust in Automation: Designing for Appropriate Reliance," *Human Factors*, vol. 46, no. 1, pp. 50–80, 2004, doi: 10.1518/hfes.46.1.50_30392.

[23] B. Green, "The Flaws of Policies Requiring Human Oversight of Government Algorithms," *Comput. Law Secur. Rev.*, vol. 45, 2022, doi: 10.1016/j.clsr.2022.105681.

---

*Anonymized artifact (harnesses, generations, human-study response sheets, adjudication, analysis scripts): [ANONYMIZED-ARTIFACT-LINK — withheld for double-blind review].*
