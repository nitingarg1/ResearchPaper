# A Specification-Driven Governance Framework for AI-Assisted Software Engineering

*[Author Name(s)] — [Affiliation] — [email@domain]*
*[Conference track / submission ID — fill before submission]*

---

## Abstract

AI coding assistants now write a large share of production software, and they write it fast. This speed creates a new problem. The work of software engineering shifts from writing code to verifying it, and most teams lack a structured way to govern that shift. As a result, AI-generated code introduces security defects, functional bugs, and gradual drift from intended behavior. This paper proposes a specification-driven governance framework that treats the specification as the primary governance artifact across the development lifecycle. The framework adds a specification review gate that mirrors the high-level and low-level design reviews already trusted in mature engineering. Teams review the specification before generation rather than auditing generated code after the fact, which moves control to the cheapest and highest-leverage point in the workflow. We then review generated code against the approved specification and design documents, flag any drift, and bring a human into the loop to reconcile the code with the design. We map specification artifacts to concrete lifecycle control points, and we connect known AI-code failure modes to the governance gaps they exploit. We validate the framework through a representative case study that walks the workflow end to end. The framework reduces production risk while preserving the velocity gains that make AI assistance valuable.

*Keywords—AI-assisted software engineering, code generation, software governance, specification-driven development, large language models, software quality, production risk*

---

## I. Introduction

### 1.1 Problem Motivation

AI coding assistants have moved from novelty to infrastructure. Tools built on large language models now generate code across the full software development lifecycle, and surveys report broad adoption across the industry [1], [2]. These tools accelerate routine coding work, and they shoulder tasks that once consumed hours of developer time. The productivity story is real, and it explains why adoption has been so fast.

The reliability story is harder. Controlled studies report large productivity gains on well-scoped tasks, yet the same body of work documents slowdowns and quality concerns under realistic conditions [3]. The tools generate functionally correct code in many cases, but they also generate code that compiles and runs while hiding defects [4], [5]. This gap between speed and trust is the central problem of AI-assisted engineering, and it is the problem this paper addresses.

### 1.2 Problem Statement

The core problem is a governance gap. AI assistants increase the volume of code, but they do not increase the assurance that the code is correct, secure, or aligned with intent. The bottleneck moves from authorship to verification, and verification is slow. Empirical studies of real projects show the consequences. Security weaknesses appear in AI-generated code committed to production repositories [6]. Bugs cluster in recognizable patterns, including hallucinated objects and misused interfaces [7], [8]. Over many iterations, generated code drifts away from the behavior the team intended.

Existing work treats this problem mainly at the point of output. Teams review what the model produces, and they add checks after generation. This approach is necessary, but it is expensive, and it scales poorly as code volume grows. No widely adopted framework treats the specification itself as the enforceable control layer across the lifecycle. That gap is what we set out to close.

### 1.3 Research Question

This paper asks a focused question:

> How can a specification-driven governance framework reduce production risk and code drift in AI-assisted software engineering while preserving developer velocity?

The question joins two goals that often compete. We want stronger control, and we want to keep the speed that makes AI assistance worthwhile. A useful framework must serve both.

### 1.4 Our Contribution

We make four contributions.

First, we propose a specification-driven governance framework that maps specification artifacts to concrete lifecycle control points. The centerpiece is a specification review gate. Mature teams already run formal high-level design (HLD) and low-level design (LLD) reviews before they build, and our framework applies the same discipline to the specification before any code is generated. We review the specification minutely, in the same way teams review an HLD and an LLD. The premise is simple. Large language models produce strong code when they receive clear, reviewed instructions, much as a capable intern performs well when given a precise brief and a playbook to follow. We therefore review the input rather than only auditing the output.

Second, we close the loop between documents and code at build time. Once the specification, HLD, and LLD are reviewed and approved, the framework treats all three documents as the reference baseline for the generated code. We review the LLM output against this baseline and flag any drift from the agreed design. Each flagged drift triggers a human-in-the-loop decision, because the human makes the final call on what is correct. The team then either corrects the code or updates the documents, so the code and the design stay aligned.

Third, we present a risk taxonomy that connects AI-code failure modes to the governance gaps they exploit. The taxonomy links hallucination, security defects, and behavioral drift to specific points in the lifecycle where a specification control would have caught them.

Fourth, we validate the framework through a representative case study. The study walks the workflow from specification to deployment, and it shows how the framework lowers production risk without erasing velocity gains.

### 1.5 Paper Organization

The rest of this paper proceeds as follows. Section II reviews specification-driven development, evidence on AI-code quality, and existing governance approaches, and it positions our work against the closest prior frameworks. Section III presents the governance framework and the specification review gate. Section IV validates the framework through a representative case study. Section V discusses implications and boundaries. Section VI states threats to validity, and Section VII concludes.

---

## II. Related Work

We organize related work into four parts. We first review specification-driven development, which gives us the idea of the specification as a primary artifact. We then survey empirical evidence on the quality and reliability of AI-generated code, which defines the problem our framework targets. We next examine existing governance approaches for AI-assisted development. We close by positioning our framework against the closest prior work.

### 2.1 Specification-Driven Development

Specification-driven development inverts the traditional workflow. It treats the specification as the source of truth and treats code as a generated or verified secondary artifact. Piskala surveys this approach for the era of AI coding assistants and defines three levels of specification rigor, from spec-first to spec-anchored to spec-as-source [9]. This work frames the specification as the control point for AI generation, and it motivates our use of the specification as a governance artifact.

Marri extends the idea into the security domain [10]. The work embeds non-negotiable security principles into the specification layer through a versioned, machine-readable constitution, and it derives those principles from the CWE and MITRE Top 25 vulnerabilities. A banking case study reports a 73% reduction in security defects compared to unconstrained AI generation [10]. This result supports a key premise of our framework. A reviewed, explicit specification produces measurably safer code than free-form generation. Our framework generalizes this premise beyond security to cover functional correctness and behavioral drift.

### 2.2 Quality and Reliability of AI-Generated Code

A growing body of empirical work measures how well AI assistants actually generate code, and the results justify a governance response. Li et al. evaluate five mainstream code generation tools across five programming languages and 65,325 code suggestions [4]. They report limited functional correctness and pervasive code smells, and they find that even the best tool reaches only moderate success rates. Kharma et al. study generated code across four languages and five model families using static and dynamic analysis [5]. They find recurring memory safety issues, hard-coded secrets, and cryptographic misuse, and they note that many models fail to use modern secure-coding features.

Other studies confirm the pattern. Molison et al. compare the internal quality of AI-generated and human-written code and find meaningful gaps in maintainability and reliability [11]. Sun et al. apply the ISO/IEC 25010 quality model and report that improvements in one quality dimension often come at the cost of another [12]. Wadhwa et al. propose CORE, a pair of language models that revise code to resolve static-analysis findings, and they show that automated revision still needs a ranking step to avoid unintended functional changes [13]. Together these studies show that AI-generated code passes tests far more often than it passes with quality, which is the gap a governance framework must address.

Failure-mode studies sharpen this picture. Tambon et al. conduct an empirical study of bugs in LLM-generated code and identify recurring patterns, including hallucinated objects [7]. Zhang et al. study hallucinations in practical code generation and trace their phenomena, mechanisms, and mitigations [8]. Fu et al. analyze Copilot-generated code in real GitHub projects and document concrete security weaknesses that reach production repositories [6]. These works supply the failure categories that our risk taxonomy organizes in Section III.

### 2.3 Governance Approaches for AI-Assisted Development

Several recent frameworks respond to these risks. Navneet and Chandra propose the SAFE-AI framework, which emphasizes safety, auditability, feedback, and explainability, and which introduces a taxonomy of suggestive, generative, autonomous, and destructive AI behaviors [14]. Lyashkevych et al. update the traditional risk taxonomy with an LLM-specific taxonomy that maps risks across eight stages of the software development lifecycle [15]. We draw on this taxonomy when we connect failure modes to lifecycle stages.

Taldenko addresses the governance gap between code production speed and code quality assurance [16]. The work proposes a five-phase Engineering Control and Verification Model that assigns responsibility to both automated toolchains and human engineers at each lifecycle stage. Alenezi argues that software engineering should reorganize around orchestration, verification, and human-AI collaboration, and the work proposes a conceptual framework with governance models for an agentic future [17]. Sonkin and Tudose move from concept to mechanism with a workflow-centric framework that adds context discovery, self-healing, rollback, and coding-standard enforcement to end-to-end generation [18]. These approaches confirm that the community sees governance as the missing layer, and they inform our design.

### 2.4 Positioning and Research Gap

Our framework shares a goal with this prior work, but it differs in where it places control. The closest work is Farrag, who defines the Productivity-Reliability Paradox and proposes a Specification Governance Model grounded in Transaction Cost Economics [3]. Farrag classifies six methodologies under three AI integration tiers and argues that specification discipline, not model capability, is the binding constraint on AI-assisted dependability. We agree with that central claim, and we build on it. Our framework differs in three concrete ways.

First, we ground governance in established engineering practice rather than in economic theory. We model the specification review gate on the HLD and LLD design reviews that mature teams already run, which gives the framework an adoption path that practitioners recognize. Second, we make the specification an operational control point, not a classification axis. We specify how the specification, HLD, and LLD act as a reference baseline, how we detect drift against that baseline, and how a human reconciles each flagged drift. Third, we treat drift detection as a first-class mechanism. We compare generated code against the approved documents and route every disagreement to a human decision, which directly targets the drift that empirical studies repeatedly observe [7], [8], [6].

The other governance frameworks differ from ours in scope. Marri constrains the specification for security alone [10], while we govern functional correctness and drift as well. Taldenko centers control on human verification checkpoints [16], while we center control on the reviewed specification and treat human review as the reconciliation step for flagged drift. Alenezi describes the competencies an agentic future will need [17], while we provide a concrete, reviewable workflow. To our knowledge, no prior framework combines a minutely reviewed specification, a document-versus-code drift check, and human-in-the-loop reconciliation into a single governance loop. That combination is the gap we close.

---

## III. The Governance Framework

This section presents our framework. We first give an overview and state the design principles. We then describe the five lifecycle control points. We detail the specification review gate, the document-versus-code drift loop, and the human-in-the-loop reconciliation step. We close with the risk taxonomy that links failure modes to control points.

### 3.1 Overview and Design Principles

The framework rests on one idea. The specification is the governance artifact, and every control point in the lifecycle derives its authority from it. We treat AI code generation as a capable but unsupervised activity, and we surround it with controls that mirror the reviews teams already trust.

Three principles guide the design. First, govern the input before the output. A reviewed specification is cheaper to fix than generated code, so we move the heaviest review to the specification stage. Second, make the baseline explicit. The approved specification, HLD, and LLD form a single reference baseline, and every later check compares against it. Third, keep a human in the loop for judgment, not for volume. Automation flags drift, but a human decides what is correct, which keeps human effort focused on the decisions that matter.

These principles answer the competing goals from Section I. We gain control by reviewing the specification and by checking code against it, and we keep velocity by letting the model generate freely once the specification is approved.

### 3.2 Lifecycle Control Points

The framework defines five control points. Figure 1 shows them as a connected flow, and each point produces an artifact that the next point consumes.

The first control point is **specification authoring**. The team writes the specification, the HLD, and the LLD before any code is generated. The second control point is the **specification review gate**, where reviewers examine these documents minutely and approve them as the baseline. The third control point is **guided generation**, where the model generates code from the approved documents. The fourth control point is **drift detection**, where we compare the generated code against the baseline and flag any divergence. The fifth control point is **reconciliation**, where a human resolves each flagged drift and the team updates either the code or the documents.

Figure 1 illustrates the reference flow.

![](figures/figure1.png)

*Figure 1. Reference flow of the specification-driven governance framework. The approved specification, HLD, and LLD form the baseline (purple) that governs generation, drift detection, and reconciliation. A flagged drift routes to a human, who either corrects the code or updates the documents and re-approves the baseline.*

### 3.3 The Specification Review Gate

The specification review gate is the centerpiece of the framework, and it is where we move governance to its highest-leverage point. Mature teams already run formal HLD and LLD reviews before they build, and these reviews catch design defects while they are still cheap to fix. We apply the same discipline to the specification that drives AI generation.

The gate works as follows. The team prepares the specification together with the HLD and the LLD. Reviewers then examine the documents minutely, in the same way they review an HLD and an LLD today. They check the documents for completeness, for clear interfaces, for explicit constraints, and for testable behavior. They resolve ambiguity before generation, because ambiguity in the specification becomes defect in the code. The gate approves the documents only when they are clear enough to act as a baseline.

This step reflects a simple observation. Large language models produce strong code when they receive clear, reviewed instructions, much as a capable intern performs well when given a precise brief and a playbook to follow. The empirical evidence supports the observation. Marri shows that explicit, constrained specifications reduce security defects by 73% relative to unconstrained generation [10]. We extend this result by reviewing the full specification, not only its security constraints, so that the baseline governs functional behavior as well.

### 3.4 The Document-Versus-Code Drift Loop

A reviewed specification improves generation, but it does not guarantee that the generated code matches the baseline. Models still hallucinate objects, misuse interfaces, and introduce subtle logic errors [7], [8]. The framework therefore adds a drift loop that compares the code against the documents after generation.

The loop has three steps. First, we treat the approved specification, HLD, and LLD as the single reference baseline. Second, we review the generated code against this baseline and flag any drift, where drift is any divergence between the code and the agreed design. Drift includes a missing interface, an added behavior, a changed data contract, or a security control that the specification required but the code omitted. Third, we route each flagged drift to reconciliation.

This loop targets the failure that empirical studies repeatedly observe. Generated code often passes its tests while it diverges from intent [12], and security weaknesses reach production repositories when no baseline catches them [6]. By comparing code against an explicit baseline, the loop surfaces these divergences before the code ships.

Figure 2 shows the interaction between the participants in the loop.

![](figures/figure2.png)

*Figure 2. Drift loop interaction. The approved baseline governs generation, the drift check compares code against the baseline, and the human reconciles each flagged drift by either correcting the code or updating the documents.*

### 3.5 Human-in-the-Loop Reconciliation

Drift detection flags divergence, but it does not decide what is correct. The framework reserves that judgment for a human. For each flagged drift, a reviewer makes the final call, because the specification and the code can both be wrong, and only a human can weigh the trade-off.

Reconciliation has two outcomes. When the specification is correct and the code diverges, the team corrects the code to match the baseline. When the code reveals a better design or a missing requirement, the team updates the documents and re-approves the baseline. Either way, the code and the design return to alignment, and the baseline stays authoritative. This step keeps human effort focused on judgment rather than on volume, which preserves velocity while it protects correctness.

### 3.6 Risk Taxonomy

The framework targets specific failures, and we organize them in a risk taxonomy. Table I maps each failure mode to the governance gap it exploits and to the control point that addresses it. We derive the failure modes from the empirical studies in Section II [7], [8], [6], and we map them to lifecycle stages in the manner of Lyashkevych et al. [15].

*Table I. Risk taxonomy mapping AI-code failure modes to governance gaps and framework control points.*

| Failure mode | Governance gap exploited | Framework control point |
|--------------|--------------------------|-------------------------|
| Specification ambiguity | No review of the input before generation | Specification review gate (3.3) |
| Hallucinated object or API [7], [8] | No baseline to compare generated code against | Drift detection (3.4) |
| Missing or weak security control [6] | Security intent absent from the reviewed baseline | Specification review gate (3.3) + drift detection (3.4) |
| Changed data contract or interface | No check that code matches the agreed design | Drift detection (3.4) |
| Behavioral drift across iterations [12] | No authoritative source of truth for intent | Reconciliation (3.5) |
| Unintended functional change during revision [13] | Automated fixes applied without human judgment | Human-in-the-loop reconciliation (3.5) |

The taxonomy shows how the control points work together. The review gate removes ambiguity and encodes intent. Drift detection catches divergence from that intent. Reconciliation resolves the divergence and keeps the baseline authoritative. Each failure mode meets a control point that is designed to catch it, which is how the framework reduces production risk without slowing generation.

---

## IV. Evaluation

We validate the framework through a representative case study. The case study walks the full workflow on a single scenario, and it shows how each control point catches a real failure. We describe the scenario, we apply the framework step by step, and we compare the outcome against unconstrained generation. The scenario is anonymized and illustrative, so we report observed behavior rather than statistical results.

### 4.1 Scenario and Method

The scenario is a premium-payment microservice for an insurance platform. The service accepts a premium payment, validates the policy, applies the payment to the policy balance, and emits a payment-confirmed event. We chose this scenario for two reasons. It reflects a regulated, high-stakes domain where correctness and auditability matter, and it follows a common microservices pattern that generalizes beyond insurance.

We apply the framework as a structured walkthrough. We author the specification, HLD, and LLD. We run them through the review gate, and we generate the service with a large language model. We then detect drift against the baseline and reconcile each flagged drift. We also generate the same service without the framework and compare the two outcomes. We measure the comparison by the defects that reach the candidate code and by the stage at which each defect is caught.

### 4.2 Applying the Framework

**Specification authoring.** The team writes three documents. The specification states the functional behavior, the payment states, and the audit requirements. The HLD defines the service boundaries, the upstream policy service, and the downstream event bus. The LLD defines the payment state machine, the data contracts, and the idempotency rule for repeated payment requests.

**Specification review gate.** Reviewers examine the documents minutely. They find two problems before any code exists. First, the specification leaves the behavior for a duplicate payment request ambiguous, because it does not state whether a repeated request applies the payment twice. Second, the LLD omits the audit field that the platform requires for every financial transaction. The reviewers resolve both problems. They add an explicit idempotency rule, and they add the audit field to the data contract. The gate then approves the documents as the baseline.

Figure 3 shows the approved payment state machine that the LLD defines.

![](figures/figure3.png)

*Figure 3. Approved payment state machine from the LLD. The duplicate-request path (Validated to Confirmed) was added during the review gate to enforce idempotency and prevent a double apply.*

**Guided generation.** The model generates the service from the approved documents. The clear specification gives the model a precise brief, and the generated code follows the state machine and the data contracts for most of the behavior.

**Drift detection.** We compare the generated code against the baseline and flag two drifts. First, the code implements the happy path correctly but ignores the idempotency rule, so a repeated payment request applies the payment twice. This is a behavioral drift from the LLD. Second, the code writes the audit record but omits one required field from the data contract, which is a changed-contract drift. Both drifts pass the unit tests the model generated, because the tests do not cover the duplicate-request case or the full audit contract. This matches the pattern that prior studies report, where generated code passes its tests while it diverges from intent [12], [8].

**Reconciliation.** A reviewer resolves each flagged drift. For the idempotency drift, the specification is correct and the code is wrong, so the team corrects the code to honor the idempotency rule. For the audit-field drift, the reviewer confirms that the contract is correct and the code is incomplete, so the team corrects the code to write the full audit record. The code and the baseline return to alignment, and the service is checked in.

### 4.3 Comparison Against Unconstrained Generation

We then generate the same service without the framework. We give the model a short, informal prompt that describes the service in two sentences, which reflects common practice. The unconstrained run produces working code quickly, but it carries the same two defects into the candidate code, and it adds a third. It applies duplicate payments, it omits the audit field, and it validates the policy with a weaker check that a reviewed specification would have caught. No baseline exists to compare against, so the defects survive until a human reads the code in detail.

Table II summarizes the comparison. The framework catches the ambiguity and the missing audit field at the review gate, before generation. It catches the idempotency and audit drifts at drift detection, before check-in. The unconstrained run catches nothing until late code review, and it relies on a reviewer noticing defects in code that already passes its tests.

*Table II. Defect handling with and without the framework.*

| Defect | Without framework | With framework | Caught at |
|--------|-------------------|----------------|-----------|
| Duplicate-payment ambiguity | Reaches code as a double-apply bug | Resolved in the specification | Review gate (pre-generation) |
| Missing audit field | Reaches code, passes tests | Added to the contract, enforced | Review gate + drift detection |
| Idempotency not implemented | Survives to late review | Flagged and corrected | Drift detection (pre-check-in) |
| Weak policy validation | Survives to late review | Prevented by reviewed specification | Review gate (pre-generation) |

### 4.4 Observations

The case study supports three observations. First, the review gate moves defect discovery earlier, where defects are cheaper to fix. The framework catches the ambiguity and the missing field before any code exists. Second, the drift loop catches divergence that tests miss, because it compares code against intent rather than against itself. The idempotency and audit drifts pass the generated tests, yet the baseline comparison surfaces them. Third, the framework preserves velocity. Generation runs freely once the documents are approved, and the human spends effort only on the flagged drifts.

Figure 4 makes the first observation concrete. It shows where each defect is caught along the lifecycle, with and without the framework. The framework shifts every defect left, away from late code review and toward the specification stage.

![](figures/figure4.png)

*Figure 4. Defect-catch comparison. Without the framework, all defects survive to late code review. With the framework, the review gate and drift detection catch every defect before check-in, which shifts discovery left. The audit-field defect appears in both framework stages because the review gate adds it to the contract and drift detection confirms its presence in the code.*

These observations align with the framework's design goals, and they show the governance loop working end to end. We treat them as illustrative rather than conclusive, and we discuss the limits of this evidence in Section VI.

---

## V. Discussion

This section interprets the framework's value, states where it applies, and outlines future work. We address both the research community and practitioners, because the framework speaks to both.

### 5.1 Implications

The framework reframes where governance belongs in AI-assisted development. Most current practice reviews the model output, and that practice grows expensive as code volume rises [16], [6]. We move the heavy review to the specification, where one review shapes all the code that follows. This shift turns governance from a per-output cost into a per-specification cost, which scales far better as teams generate more code.

The framework also reframes the role of the human. We do not ask the human to read every line the model writes. We ask the human to review the specification once and then to judge only the drifts the framework flags. This division of labor matches the strengths of each party. The model generates at scale, the automated check finds divergence, and the human supplies judgment. The result keeps people focused on decisions rather than on volume.

For researchers, the framework offers a concrete, testable governance loop. Prior work argues that specification discipline is the binding constraint on AI-assisted dependability [3], and our framework operationalizes that argument with a review gate, a drift check, and a reconciliation step. Researchers can measure each control point, and they can compare it against alternatives. For practitioners, the framework offers an adoption path that fits existing process. Teams that already run HLD and LLD reviews can extend those reviews to the specification with little new overhead, which lowers the barrier to adoption.

### 5.2 When the Framework Applies

The framework is not free, and it does not fit every project. The review gate adds upfront effort, and that effort pays off only when correctness matters enough to justify it. The framework suits regulated, high-stakes, or long-lived systems, where defects are costly and intent must stay clear over time. Our insurance scenario is a natural fit, and similar domains such as finance and healthcare share the same need.

The framework fits less well for exploratory or throwaway work. A prototype that no one will maintain does not justify a full specification review, and a small script gains little from a drift loop. We also assume that the team can write a clear specification, HLD, and LLD. Teams that lack this practice must build it first, which is a real cost. The framework therefore complements, rather than replaces, the workflow-centric tooling that targets faster, lighter generation [18]. Teams should match the level of governance to the stakes of the work.

### 5.3 Future Work

Two directions follow from this work. The first direction extends the specification beyond build time. In this paper, the specification governs the code up to check-in, and the baseline returns the code and the design to alignment. A natural next step makes the specification the durable source of truth after check-in as well. Under this model, every later change starts from the specification, and the framework keeps intent and implementation aligned during migration, deprecation, and other maintenance tasks across the software development lifecycle. This direction needs evidence that a single paper cannot supply, because it requires observing a system as it evolves over time. We leave it to future work and to a follow-on study, and we expect it to strengthen the case for specifications as long-lived governance artifacts.

The second direction concerns automation and measurement. Our drift detection relies on human review against the baseline, and future work can automate parts of that comparison, for example by checking generated code against the data contracts and the state machine in the LLD. Future work can also evaluate the framework at scale, with controlled studies that measure defect rates, review effort, and delivery time across many projects. Such studies would move the evidence from illustrative to empirical, and they would test the framework against the alternatives we surveyed in Section II.

---

## VI. Threats to Validity

We report the threats to validity that affect our results, and we group them as construct, internal, and external threats.

### 6.1 Construct Validity

Construct validity concerns whether our case study measures what we claim. We measure governance value by the defects that reach the candidate code and by the stage at which each defect is caught. This measure captures early detection well, but it does not capture every dimension of code quality, such as long-term maintainability. We chose defects and detection stage because they connect directly to production risk. A fuller construct would include more quality dimensions, in the manner of the ISO/IEC 25010 model [12].

### 6.2 Internal Validity

Internal validity concerns whether the framework, rather than some other factor, produced the observed outcome. The case study is a structured walkthrough that we conducted, so author bias is a real threat. We may have framed the specification or the prompt in ways that favored the framework. We reduced this threat by using a realistic prompt for the unconstrained baseline and by reporting the specific defects rather than a summary score. We did not eliminate the threat, because a single self-conducted walkthrough cannot rule out bias on its own.

### 6.3 External Validity

External validity concerns whether our results generalize. We validated the framework on one scenario in one domain, so we cannot claim that the results transfer to all projects. The insurance premium-payment service reflects a regulated, high-stakes domain, and the framework may behave differently in other settings. We also studied a single generation run rather than many, which limits the strength of any general claim. We designed the scenario around a common microservices pattern to improve transfer, but only broader studies can establish generalization. We treat the case study as illustrative evidence for the framework's design, not as proof of its effect.

---

## VII. Conclusion

AI coding assistants have made code abundant, and they have made verification the new bottleneck. This shift creates a governance gap, and that gap lets security defects, functional bugs, and behavioral drift reach production. We proposed a specification-driven governance framework that closes the gap by treating the specification as the governance artifact. The framework adds a specification review gate that mirrors the HLD and LLD reviews teams already trust, and it reviews the input before it audits the output. It then compares generated code against the approved specification, HLD, and LLD, flags any drift, and routes each drift to a human who reconciles the code with the design.

We organized the framework around five control points, and we connected known AI-code failure modes to the gaps they exploit through a risk taxonomy. A representative case study on an insurance premium-payment service showed the governance loop working end to end. The review gate caught ambiguity and a missing audit field before any code existed. The drift loop caught divergence that the generated tests missed. The framework preserved velocity by focusing human effort on the flagged drifts. These results are illustrative, and we look forward to validating them at scale.

The broader message is simple. Specification discipline, not model capability, governs the dependability of AI-assisted software. When we review clear specifications and hold code accountable to them, we gain control without surrendering speed. Future work will extend the specification into a long-lived source of truth and will automate the drift checks, which we expect to deepen the value of governing AI-assisted engineering at the specification.

---

## References

[1] M. Alenezi and M. Akour, "AI-Driven Innovations in Software Engineering: A Review of Current Practices and Future Directions," *Applied Sciences*, vol. 15, no. 3, p. 1344, 2025.

[2] V. D. Kirova, C. S. Ku, J. R. Laracy, and T. J. Marlowe, "Software Engineering Education Must Adapt and Evolve for an LLM Environment," in *Proc. 55th ACM Tech. Symp. Computer Science Education (SIGCSE)*, 2024, doi: 10.1145/3626252.3630927.

[3] S. E. Farrag, "The Productivity-Reliability Paradox: Specification-Driven Governance for AI-Augmented Software Development," *arXiv preprint* arXiv:2605.01160, 2026.

[4] R. Li, R. Mo, Y. Zeng, Z. Liu, Z. Li, and Y. Ma, "A Multi-Dimensional Quality Evaluation of Code Generated by LLM-Based Tools Across Multiple Programming Languages," *ACM Trans. Software Engineering and Methodology*, 2026, doi: 10.1145/3800582.

[5] M. F. Kharma, S. Choi, M. Alkhanafseh, and D. Mohaisen, "Security and Quality in LLM-Generated Code: A Multi-Language, Multi-Model Analysis," *IEEE Trans. Dependable and Secure Computing*, 2026.

[6] Y. Fu, P. Liang, A. Tahir, Z. Li, M. Shahin, and J. Yu, "Security Weaknesses of Copilot-Generated Code in GitHub Projects: An Empirical Study," *ACM Trans. Software Engineering and Methodology*, 2025, doi: 10.1145/3716848.

[7] F. Tambon, A. Moradi-Dakhel, A. Nikanjam, F. Khomh, M. C. Desmarais, and G. Antoniol, "Bugs in Large Language Models Generated Code: An Empirical Study," *Empirical Software Engineering*, vol. 30, 2025, doi: 10.1007/s10664-025-10614-4.

[8] Z. Zhang, C. Wang, Y. Wang, E. Shi, and Y. Ma, "LLM Hallucinations in Practical Code Generation: Phenomena, Mechanism, and Mitigation," *Proc. ACM on Software Engineering*, 2025, doi: 10.1145/3728894.

[9] D. B. Piskala, "Spec-Driven Development: From Code to Contract in the Age of AI Coding Assistants," *arXiv preprint* arXiv:2602.00180, 2026.

[10] S. R. Marri, "Constitutional Spec-Driven Development: Enforcing Security by Construction in AI-Assisted Code Generation," *arXiv preprint* arXiv:2602.02584, 2026.

[11] A. Santa Molison, M. Moraes, G. Melo, and F. Santos, "Is LLM-Generated Code More Maintainable and Reliable Than Human-Written Code?," in *Proc. ACM/IEEE Int. Symp. Empirical Software Engineering and Measurement (ESEM)*, 2025.

[12] X. Sun, D. Ståhl, K. Sandahl, and C. Kessler, "Quality Assurance of LLM-Generated Code: Addressing Non-Functional Quality Characteristics," *arXiv preprint* arXiv:2511.10271, 2025.

[13] N. Wadhwa, J. Pradhan, A. Sonwane, S. P. Sahu, N. Natarajan, A. Kanade, and S. Parthasarathy, "CORE: Resolving Code Quality Issues Using LLMs," *Proc. ACM on Software Engineering*, vol. 1, no. FSE, 2024, doi: 10.1145/3643762.

[14] S. K. Navneet and J. Chandra, "Rethinking Autonomy: Preventing Failures in AI-Driven Software Engineering," *arXiv preprint* arXiv:2508.11824, 2025.

[15] M. Y. Lyashkevych, V. Y. Lyashkevych, and R. Y. Shuvar, "Security and Other Risks Related to LLM-Based Software Development," *Ukrainian Journal of Information Technology*, vol. 7, no. 1, 2025.

[16] I. Taldenko, "Human-in-the-Loop Governance for LLM-Generated Code: An Engineering Control, Accountability, and Verification Model in AI-Augmented Software Development," *EJSMT*, 2026.

[17] M. Alenezi, "Rethinking Software Engineering for Agentic AI Systems," *arXiv preprint* arXiv:2604.10599, 2026.

[18] V. Sonkin and C. Tudose, "Beyond Snippet Assistance: A Workflow-Centric Framework for End-to-End AI-Driven Code Generation," *Computers*, vol. 14, no. 3, p. 94, 2025.

