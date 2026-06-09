# Phase 6: Verification - Part 1 (AI Detection & Fact-Checking)

## Overview
Duration: 45-60 minutes
User Actions: Review flagged claims, approve corrections
Skill Output: AI detection score < 15%, all facts verified with citations

## ⚠️ VERIFICATION IS A HARD GATE

This phase is mandatory. No paper is considered complete without:
1. ✅ AI detection score < 15% (across 4 tools, averaged)
2. ✅ All factual claims verified with citations
3. ✅ No unsupported assertions
4. ✅ All sources properly formatted in IEEE style

Papers that don't meet these thresholds are rejected and returned for revision.

---

## Part 1: AI Detection Testing

### 1.1: AI Detection Introduction

**Display to user:**

```
═════════════════════════════════════════════════════════
PHASE 6: VERIFICATION - Part 1
AI Detection & Fact-Checking
═════════════════════════════════════════════════════════

Your paper will now undergo rigorous verification to ensure:
✓ Authentic writing (AI detection < 15%)
✓ All claims are factually verified
✓ All sources properly cited

This is the final quality gate before publication.

Starting AI Detection Tests...
```

### 1.2: Multi-Tool AI Detection

**Process:**

Skill submits paper to 4 independent AI detection tools:

1. **Originality.ai** (API call with user's API key from config.json)
   - Returns: AI percentage score
   - Threshold: < 40% for "human-like"
   - For this skill: target < 15%

2. **Turnitin** (API call with credentials)
   - Returns: Similarity percentage + AI score
   - Threshold: Focus on AI detection score
   - For this skill: target < 15%

3. **GPTZero** (API call with user's API key)
   - Returns: Human/AI probability score
   - Threshold: > 90% human for safe
   - For this skill: target < 15% AI

4. **Content at Scale** (API call with credentials)
   - Returns: AI percentage score
   - Threshold: < 25% typical
   - For this skill: target < 15%

**Important:** API keys stored in config.json (see Task 9)

### 1.3: AI Detection Results

**Skill presents results:**

```
AI DETECTION TEST RESULTS
═════════════════════════════════════════════════════════

Tool 1: Originality.ai
  AI Score: 8%
  Status: ✅ PASS (< 15%)

Tool 2: Turnitin
  AI Score: 12%
  Status: ✅ PASS (< 15%)

Tool 3: GPTZero
  AI Score: 11%
  Status: ✅ PASS (< 15%)

Tool 4: Content at Scale
  AI Score: 9%
  Status: ✅ PASS (< 15%)

FINAL VERDICT:
═════════════════════════════════════════════════════════
Average AI Detection: 10%
Status: ✅✅✅ STRONG PASS
Authenticity: HIGH - Paper reads as genuinely human-written

Next: Fact-checking all claims...
```

**If any tool fails (> 15%):**

```
AI DETECTION INCOMPLETE
═════════════════════════════════════════════════════════

Tool 3: GPTZero
  AI Score: 42%
  Status: ❌ FAIL (> 15%)

ISSUE: Paper flagged as potentially AI-generated.

POSSIBLE CAUSES:
- Overly formal/repetitive sections
- Generic technical language
- Lack of unique phrasing or authentic voice
- Missing personal interpretations

REMEDIATION:
Return to Phase 5: Execution and revise:
- Apply style profile more consistently
- Add more unique phrasing and examples
- Include personal interpretations of results
- Vary sentence structure more

After revision, run Phase 6 verification again.
```

---

## Part 1: Fact-Checking

### 1.4: Extract Factual Claims

**Skill processes paper to identify all factual claims:**

1. Parse paper and identify statements of fact:
   - Numerical data ("X% improvement")
   - Historical facts ("Year Y, Event Z")
   - Research findings ("Study showed...")
   - Technical specifications ("Algorithm uses...")

2. For each claim, categorize:
   - **Already cited** - Has reference number [1], [2], etc.
   - **Needs verification** - Stated as fact but no citation
   - **Author's original finding** - New result from this paper

**Output to skill (internal):**

```
CLAIMS REQUIRING VERIFICATION
Total: 47 claims extracted

CLAIM 1: "Transfer learning reduces training time by 40%"
  Status: Needs verification
  Location: Results section, paragraph 2
  Severity: HIGH (quantitative claim)

CLAIM 2: "CUDA was introduced in 2006"
  Status: Already cited
  Citation: [3]
  Verification: SKIP (has citation)

CLAIM 3: "Our approach improves inference latency by 35%"
  Status: Author's original finding
  Location: Results section
  Verification: VERIFY with cited sources for reasonableness
```

### 1.5: Fact-Checking Process

**For each claim needing verification:**

1. **Search verification sources:**
   - Google Scholar: Query claim
   - arXiv: Search related papers
   - IEEE Xplore: Search for technical specs
   - Factcheck.org (for general claims)
   - Domain-specific sources (Wikipedia for historical facts)

2. **Find supporting evidence:**
   - Does the claim match published research?
   - Is the data/statistic accurate?
   - Are dates/years correct?
   - Are technical specs accurate?

3. **Determine verification status:**
   - ✅ **VERIFIED** - Confirmed by authoritative source
   - ⚠️ **QUESTIONABLE** - Limited evidence or conflicting info
   - ❌ **FALSE** - Contradicted by evidence
   - ❓ **UNDETERMINED** - Cannot verify with available sources

### 1.6: Fact-Check Results Presentation

**Skill presents findings to user:**

```
FACT-CHECKING RESULTS
═════════════════════════════════════════════════════════

Total Claims Checked: 47
✅ Verified: 42 (89%)
⚠️ Questionable: 4 (9%)
❌ False: 1 (2%)
❓ Undetermined: 0

DETAILS:

✅ VERIFIED CLAIMS (no action needed):
- "Transfer learning reduces training time" - Confirmed by [5], [7], [12]
- "CUDA introduced in 2006" - Verified via NVIDIA docs
- "PyTorch dominates research landscape" - Confirmed by multiple sources

⚠️ QUESTIONABLE CLAIMS (review required):
1. "Cloud computing market expected to reach $1.2T by 2030"
   Evidence: Limited to one market research report
   Recommendation: Cite the specific report [8] or rephrase as estimate
   User action: Accept estimate with citation / Revise to conservative figure

2. "Average GPU utilization in production is 60%"
   Evidence: Found in one industrial survey, not peer-reviewed
   Recommendation: Clarify this is industry survey data, cite [15]
   User action: Add context / Revise to published research

3. "Transformer models require 10x more compute than RNNs"
   Evidence: Varies by implementation; some sources say 5x, others 10x
   Recommendation: Specify conditions or cite multiple sources
   User action: Revise to "Transformers typically require 5-10x more compute" with citations

4. "Memory bandwidth is the primary bottleneck in modern GPUs"
   Evidence: True for some workloads, false for others
   Recommendation: Specify workload type or use qualifying language
   User action: Revise to "Memory bandwidth is often a bottleneck for compute-bound workloads"

❌ FALSE CLAIMS (must be corrected):
1. "NVIDIA's A100 GPU was released in 2021"
   Actual: Released August 2020
   Location: Introduction, paragraph 3
   Action Required: Correct to "August 2020" and cite NVIDIA announcement

═════════════════════════════════════════════════════════

SUMMARY:
- 42 claims fully verified ✅
- 4 claims need your review/adjustment ⚠️
- 1 claim requires correction ❌

Ready to review and make corrections?
```

### 1.7: User Review & Correction

**For each questionable or false claim, user decides:**

```
CLAIM: "Cloud computing market expected to reach $1.2T by 2030"

Current Status: ⚠️ QUESTIONABLE
Evidence: Market research report (industry source)

Options:
A) Accept as-is with citation (acknowledges market projection)
B) Revise to more conservative estimate
C) Remove this claim
D) Cite multiple sources
E) Rephrase as "estimated" to clarify uncertainty

Type: A, B, C, D, or E
```

**User selects response, skill implements:**
- Modifies text
- Adds/updates citations
- Re-verifies if needed
- Presents corrected version

### 1.8: Completion Checkpoint

**Once all claims reviewed and corrected:**

```
FACT-CHECKING COMPLETE
═════════════════════════════════════════════════════════

✅ AI Detection: PASS (10% average)
✅ Fact-Checking: PASS (47/47 claims addressed)

Status:
- 42 verified ✅
- 4 reviewed and adjusted ⚠️
- 1 corrected ❌

All claims now have proper citations or qualification.
Paper ready for Part 2: Citation Audit & Report Generation.

Proceed to Part 2? Type "Continue" or "Review Paper Again"
```

---

## Gate Status

**HARD GATE CHECKPOINT:**

For paper to pass Part 1 and proceed to Part 2:
- ✅ AI detection score averaged < 15% across all 4 tools
- ✅ All factual claims verified or corrected
- ✅ No unsupported assertions remain
- ✅ User approved all fact-checking adjustments

If any gate fails:
- Paper fails verification
- Return to Phase 5: Execution for revisions
- Run Phase 6 verification again

---

## Next Phase
Upon passing Part 1, proceed to Phase 6 Part 2: Citation Audit & Report Generation.
