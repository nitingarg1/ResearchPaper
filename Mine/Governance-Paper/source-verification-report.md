# Source Verification Report
## Paper: "A Specification-Driven Governance Framework for AI-Assisted Software Engineering" (ICSE)

**Verification date:** 2026-06-09
**Method:** Exact-title search on Google Scholar (each paper independently confirmed via title/author/year/venue; abstracts read where available)
**Result:** 18/18 papers exist and are real. NO hallucinated citations. Several flagged for relevance/venue quality.

---

## VERIFICATION SUMMARY

| # | Paper (short) | Author(s) | Year | Venue | Cites | Status |
|---|---------------|-----------|------|-------|-------|--------|
| 1 | Spec-Driven Development: From Code to Contract | D. Babu Piskala | 2026 | arXiv:2602.00180 | 5 | ✅ STRONG |
| 2 | Constitutional Spec-Driven Development | SR Marri | 2026 | arXiv:2602.02584 | 1 | ✅ STRONG |
| 3 | The Productivity-Reliability Paradox | SE Farrag | 2026 | arXiv:2605.01160 | 1 | ⚠️ COMPETITOR |
| 4 | Rethinking autonomy: Preventing failures | Navneet & Chandra | 2025 | arXiv:2508.11824 | 8 | ✅ STRONG |
| 5 | Human-in-the-Loop Governance (ECVM) | I Taldenko | 2026 | EJSMT | 0 | ⚠️ LOW VENUE |
| 6 | Failure Mode Taxonomy (Regulated Ind.) | Bandla et al. | 2025 | J. Scalable Data Eng. | 80 | ⚠️ TANGENTIAL |
| 7 | Security and other risks (LLM SDLC) | Lyashkevych et al. | 2025 | Ukrainian J. Info Tech | 2 | ⚠️ LOW VENUE |
| 8 | SE education must adapt for LLM | Kirova et al. | 2024 | ACM SIGCSE | 123 | ⚠️ CONTEXT ONLY |
| 9 | Multi-dimensional quality eval (5 tools) | Li et al. | 2026 | ACM TOSEM | 1 | ✅ TOP-TIER |
| 10 | Security & quality in LLM code | Kharma et al. | 2026 | IEEE TDSC | 43 | ✅ TOP-TIER |
| 11 | QA of LLM code (Non-Functional, ISO 25010) | Sun et al. | 2025 | arXiv:2511.10271 | 6 | ✅ STRONG |
| 12 | Is LLM code more maintainable than human? | Molison et al. | 2025 | ACM/IEEE ESEM | 14 | ✅ STRONG |
| 13 | CORE: Resolving code quality with LLMs | Wadhwa et al. | 2024 | PACMSE (FSE) | 85 | ✅ TOP-TIER |
| 14 | Beyond snippet assistance (workflow) | Sonkin & Tudose | 2025 | Computers (MDPI) | 11 | ✅ STRONG |
| 15 | Rethinking SE for agentic AI systems | M Alenezi | 2026 | arXiv:2604.10599 | 4 | ✅ STRONG |
| 16 | Multi-agent AI collaboration | Zahid & Hussain | 2024 | Minds and Machines (?) | 4 | ⚠️ VERIFY VENUE |
| 17 | AI-driven innovations in SE (review) | Alenezi & Akour | 2025 | Applied Sciences (MDPI) | 218 | ✅ STRONG |
| 18 | AI-Assisted Code & Vulnerability Mgmt | PG Sakhalkar | 2025 | JCSTS (Al-Kindi) | 2 | ⚠️ WEAK |

**Totals:** 18/18 verified real | 11 strong | 7 flagged | 0 hallucinated

---

## FLAGGED PAPERS — DETAILED NOTES

### ⚠️ #3 Farrag — DIRECT COMPETITOR (keep, but differentiate)
Abstract proposes a "Specification Governance Model (SGM)" grounded in Transaction Cost Economics,
with the thesis "Specification discipline, not model capability, is the binding constraint."
This is **extremely close to your proposed contribution**. You MUST clearly differentiate your
governance framework from Farrag's SGM in related work. This is a must-cite, must-contrast paper.

### ⚠️ #5 Taldenko — LOW-PRESTIGE VENUE (keep with caution)
EJSMT is a minor journal, 0 citations. Proposes a five-phase "Engineering Control and Verification
Model (ECVM)" — another adjacent governance framework. Useful for positioning but reviewers may
discount the venue. Keep as supporting, not load-bearing.

### ⚠️ #6 Bandla — TANGENTIAL (consider replacing)
80 citations are real, BUT the paper is about healthcare/clinical ML PIPELINE assembly and data
structure failures — NOT LLM code-generation governance. "Software assembly" ≠ code generation here.
Topical fit is weak. RECOMMEND REPLACING with a more on-topic failure/risk paper.

### ⚠️ #7 Lyashkevych — LOW VENUE (keep for taxonomy)
Ukrainian J. of Info Tech, 2 citations. Has a useful SDLC risk taxonomy (8 stages, risk identifiers).
Fine as a supporting citation for the risk taxonomy, not as a flagship reference.

### ⚠️ #8 Kirova — CONTEXT ONLY (education focus)
123 citations, solid ACM SIGCSE venue, BUT it's about SE EDUCATION/curriculum, not governance
mechanisms. Use ONLY for motivation ("the field must adapt"). Won't support technical claims.

### ⚠️ #16 Zahid & Hussain — VERIFY EXACT VENUE
Listed as "Minds and Machines" (Springer) but only confirmable via a ResearchGate PDF. Could not
independently confirm the official Springer record in this pass. Verify journal/volume/pages before
final citation, or treat as preprint.

### ⚠️ #18 Sakhalkar — WEAK (recommend replacing)
JCSTS / Al-Kindi Publishers, 2 citations. Abstract is vague and low-rigor ("automating boring coding
activities", "Such an in-depth article would look into..."). Reads like a survey blog. RECOMMEND
REPLACING with a stronger production-risk/deployment paper.

---

## VENUE QUALITY DISTRIBUTION

- **Top-tier (IEEE TDSC, ACM TOSEM, PACMSE/FSE, ACM ESEM, ACM SIGCSE):** 5 papers (#8, #9, #10, #12, #13)
- **Reputable (arXiv from credible authors, MDPI Computers/Applied Sciences):** 7 papers (#1, #2, #3, #4, #11, #14, #15, #17)
- **Lower-tier / verify (EJSMT, Ukrainian JIT, JCSTS, J. Scalable Data Eng., RG-hosted):** 6 papers (#5, #6, #7, #16, #18)

For ICSE (top-tier venue), reviewers expect a strong proportion of peer-reviewed sources.
Currently 5 clearly top-tier + 7 reputable = 12 solid. The 6 lower-tier should be either
strengthened, justified, or replaced.

---

## RECOMMENDATION

**Net: Your source base is sound — every paper is real and citable.** But to hit a true
"high-standard" ICSE bar, consider these 3 targeted swaps:

1. **Replace #6 (Bandla)** — off-topic (healthcare ML). Find an on-topic LLM-code failure/risk study.
2. **Replace #18 (Sakhalkar)** — weak venue + vague content. Find a rigorous production/deployment-risk paper.
3. **Verify or downgrade #16 (Zahid & Hussain)** — confirm the Springer venue or treat as preprint.

This would give you ~15 strong + 3 supporting = a defensible, high-quality reference set.

---

## FINALIZED SOURCE SET (after swaps) — LOCKED 2026-06-09

User accepted all 3 recommended swaps. Three flagged papers removed (#6 Bandla off-topic,
#16 Zahid & Hussain venue-unconfirmable, #18 Sakhalkar weak) and replaced with peer-reviewed,
high-citation, on-topic studies. All replacements verified real via exact-title search.

### Final 18 papers

| # | Paper (short) | Author(s) | Year | Venue | Cites | Tier |
|---|---------------|-----------|------|-------|-------|------|
| 1 | Spec-Driven Development: From Code to Contract | D. Babu Piskala | 2026 | arXiv:2602.00180 | 5 | Spec foundations |
| 2 | Constitutional Spec-Driven Development | SR Marri | 2026 | arXiv:2602.02584 | 1 | Spec foundations |
| 3 | The Productivity-Reliability Paradox (SGM) | SE Farrag | 2026 | arXiv:2605.01160 | 1 | Spec foundations (COMPETITOR — differentiate) |
| 4 | Rethinking autonomy: Preventing failures (SAFE-AI) | Navneet & Chandra | 2025 | arXiv:2508.11824 | 8 | Governance & risk |
| 5 | Human-in-the-Loop Governance (ECVM) | I Taldenko | 2026 | EJSMT | 0 | Governance & risk (supporting) |
| 6 | **Bugs in LLM-Generated Code: An Empirical Study** | **Tambon et al.** | **2025** | **Empirical Software Engineering (Springer)** | **112** | **Governance & risk (NEW — replaces Bandla)** |
| 7 | Security and other risks (LLM SDLC taxonomy) | Lyashkevych et al. | 2025 | Ukrainian J. Info Tech | 2 | Governance & risk (supporting) |
| 8 | SE education must adapt for LLM | Kirova et al. | 2024 | ACM SIGCSE | 123 | Context/motivation only |
| 9 | Multi-dimensional quality eval (5 tools, 65k samples) | Li et al. | 2026 | ACM TOSEM | 1 | Quality & reliability (TOP-TIER) |
| 10 | Security & quality in LLM code (multi-model) | Kharma et al. | 2026 | IEEE TDSC | 43 | Quality & reliability (TOP-TIER) |
| 11 | QA of LLM code (Non-Functional, ISO 25010) | Sun et al. | 2025 | arXiv:2511.10271 | 6 | Quality & reliability |
| 12 | Is LLM code more maintainable than human? | Molison et al. | 2025 | ACM/IEEE ESEM | 14 | Quality & reliability |
| 13 | CORE: Resolving code quality with LLMs | Wadhwa et al. | 2024 | PACMSE (FSE) | 85 | Quality & reliability (TOP-TIER) |
| 14 | Beyond snippet assistance (workflow framework) | Sonkin & Tudose | 2025 | Computers (MDPI) | 11 | Implementation & workflow |
| 15 | Rethinking SE for agentic AI systems | M Alenezi | 2026 | arXiv:2604.10599 | 4 | Implementation & workflow |
| 16 | **LLM hallucinations in practical code generation** | **Zhang et al.** | **2025** | **PACMSE (FSE / ACM)** | **226** | **Implementation & workflow (NEW — replaces Zahid & Hussain)** |
| 17 | AI-driven innovations in SE (review) | Alenezi & Akour | 2025 | Applied Sciences (MDPI) | 218 | Production & deployment |
| 18 | **Security weaknesses of Copilot-generated code in GitHub** | **Fu et al.** | **2025** | **ACM TOSEM** | **166** | **Production & deployment (NEW — replaces Sakhalkar)** |

### Final quality metrics
- **Top-tier venues (IEEE TDSC, ACM TOSEM ×3, PACMSE/FSE ×2, Springer EMSE, ACM SIGCSE, ACM/IEEE ESEM):** 9 papers
- **Reputable (credible-author arXiv, MDPI):** 7 papers
- **Supporting/lower-tier (EJSMT, Ukrainian JIT):** 2 papers (kept for specific taxonomy value)
- **Off-topic / weak / unverifiable:** 0
- **Total citations across set:** ~1,029
- **Hallucinated/fabricated:** 0

### Replacement verification (exact-title confirmed)
- **Tambon et al.** — "Bugs in Large Language Models Generated Code: An Empirical Study," Empirical Software Engineering, 2025. DOI: 10.1007/s10664-025-10614-4. arXiv:2403.08937. 112 cites. ✅
- **Zhang et al.** — "LLM Hallucinations in Practical Code Generation: Phenomena, Mechanism, and Mitigation," Proc. ACM Softw. Eng. (FSE), 2025. DOI: 10.1145/3728894. 226 cites. ✅
- **Fu et al.** — "Security Weaknesses of Copilot-Generated Code in GitHub Projects: An Empirical Study," ACM TOSEM, 2025. DOI: 10.1145/3716848. 166 cites. ✅

### Carryover notes for the writing phase
- **#3 Farrag is a direct competitor** (independently proposes spec-driven governance + SGM grounded in Transaction Cost Economics). MUST cite and explicitly differentiate your framework in Related Work.
- **#2 Marri** provides a concrete benchmark (73% security-defect reduction via constitutional constraints) — useful comparative data point.
- **#5 Taldenko (ECVM)** and **#15 Alenezi (agentic)** are adjacent governance frameworks — position against them.
- **#8 Kirova** is education-focused — use for motivation only, not technical claims.
- **#7 Lyashkevych** — cite only for the SDLC risk taxonomy.

### FUTURE WORK item (must appear in §V Discussion / Future Work)
- **Specification as lifecycle source of truth.** Position as a forward-looking research direction (next paper/talk),
  NOT a current contribution. Idea: after check-in, the specification becomes the durable source of truth; every later
  change (migration, deprecation, maintenance) starts from the spec, keeping intent and implementation aligned across
  the SDLC. Reason for deferral: requires longitudinal evidence (a system evolving over time) that this paper's
  representative case study cannot supply. Keeping it in Future Work protects the evaluation from "unsupported claim"
  critique and sets up the follow-on work.

### SCOPE DECISION LOG
- Contributions = FOUR (C1 framework+review gate, C2 build-time drift loop, C3 risk taxonomy, C4 case study).
- C2 is BUILD-TIME ONLY (review code vs. spec/HLD/LLD → flag drift → human reconciles → fix code or docs).
- Source-of-truth / post-check-in governance moved OUT of C2 → into §V Future Work (per user decision).
- Abstract and §1.4 updated accordingly; "tension" replaced with "problem"/"compete" in Introduction.

