# Phase 4: Planning

## Overview
Duration: 30-45 minutes
User Actions: Review and approve plan
Skill Output: Approved detailed plan, sources, outline

## Sub-Steps

### 4.1: Research Question Refinement

**Objective:** Convert broad topic into precise research question

**Skill Process:**
The skill asks clarifying questions to focus the topic:

1. "What specific problem are you solving?"
   - Make broad topic concrete
   - Identify the gap in existing work

2. "Who cares about this problem?"
   - Define audience/stakeholders
   - Articulate significance

3. "What's novel about your approach?"
   - Distinguish from existing work
   - Highlight your contribution

4. "How will you validate your contribution?"
   - Describe evidence/proof
   - Outline experimental/analytical approach

**Output:** Crystal-clear research question (1-3 sentences)

**Example Transformation:**
```
BEFORE: "Machine learning in the cloud"
AFTER: "How can transfer learning reduce training time for cloud-native 
        deep learning workloads by 40% while maintaining model accuracy?"
```

---

### 4.2: Source Collection & Organization

**If Option A (Auto-Discovery):**

1. Construct search queries:
   - Primary keywords: [from topic]
   - Secondary keywords: [domain-specific terms]
   - Venue filters: [IEEE journals/conferences]
   - Date range: [user-specified]

2. Search:
   - Google Scholar: `topic keywords + IEEE`
   - arXiv: `computer science papers`
   - IEEE Xplore: `conference proceedings`
   - ResearchGate: `researcher papers`

3. Return 25-30 candidate papers with:
   - Title, authors, publication year
   - Brief summary (abstract or auto-generated)
   - Relevance score (1-10)
   - How it relates to user's topic

4. User selects top 15-20 papers they want included

**If Option B (User-Provided):**

1. User provides papers (PDFs, links, or titles)
2. Skill indexes and summarizes each
3. Confirm at least 10-15 sources

**For All Sources:**

After collecting, skill:

1. **Extracts key information from each paper:**
   - Main findings/contributions
   - Methodology used
   - Data/experiments
   - Conclusions

2. **Creates conflict matrix:**
   - Which papers agree/disagree?
   - Contradictory findings identified
   - Resolution suggested by newer research

3. **Flags critical sources:**
   - Foundational papers (must cite)
   - Recent advances (if available)
   - Papers directly supporting user's topic

4. **Identifies gaps:**
   - What's NOT covered in existing work?
   - Where is user's contribution novel?

**Output to User:**

```
SOURCE COLLECTION COMPLETE
===========================

Total Sources: 18 papers
Average publication year: 2022
Venues: 12 IEEE, 4 arXiv, 2 Others

KEY FINDINGS ACROSS SOURCES:
- Strong agreement on: [consensus area]
- Conflicting views on: [disagreement area]
- Gap identified: [opportunity for your work]

CRITICAL SOURCES (Must cite):
[Top 3-5 foundational papers]

SOURCES DIRECTLY SUPPORTING YOUR APPROACH:
[Papers validating user's methodology/approach]

Ready to see the outline?
```

---

### 4.3: Detailed Outline Generation

**Objective:** Create multi-level outline following IEEE standards

**Outline Structure:**

```
I. ABSTRACT (100-150 words)
   - Problem statement
   - Your approach/solution
   - Key results
   - Implications

II. INTRODUCTION (15-20% of paper)
   1. Opening hook / problem motivation
   2. Statement of the problem
   3. Why this matters (significance)
   4. Research question (from 4.1)
   5. Your contribution statement
   6. Paper organization preview

III. RELATED WORK (15-20% of paper)
   1. Overview of existing approaches
   2. Taxonomy of solutions
   3. How your work differs
   4. What you're advancing
   5. Gaps your work addresses

IV. METHODOLOGY / APPROACH (25-30% of paper)
   1. High-level approach
   2. Detailed methodology
   3. Data sources (if applicable)
   4. Experimental setup
   5. Tools, frameworks, technologies
   6. Validation approach

V. RESULTS / FINDINGS (20-25% of paper)
   1. Key results presented
   2. Data visualizations
   3. Analysis of results
   4. Interpretation
   5. Comparison to baselines (if applicable)

VI. DISCUSSION (10-15% of paper)
   1. What results mean
   2. Implications of findings
   3. Limitations acknowledged
   4. Future work directions
   5. Practical applications

VII. CONCLUSION (5-10% of paper)
   1. Summary of contribution
   2. Impact/significance
   3. Call to action or research direction

VIII. REFERENCES (IEEE style, 15-30 citations)
   - Format: [1] First Initial. Last, "Title," Journal, vol., no., pp., Year.
```

**Skill Actions:**
- Create detailed outline with 2-3 sentences per section explaining what goes there
- Include specific examples based on user's topic and sources
- Ensure outline incorporates key findings from sources
- Map outline to IEEE standards compliance

---

### 4.4: IEEE Standards Mapping

**Objective:** Verify outline complies with IEEE standards

**Verification Checklist:**

```
SECTION STRUCTURE:
✓ Abstract present (100-150 words)
✓ Introduction with clear problem statement
✓ Related work section for literature review
✓ Methodology section explaining approach
✓ Results/Findings section with data/analysis
✓ Discussion section interpreting results
✓ Conclusion with summary and future work
✓ References in proper format

FORMATTING REQUIREMENTS:
✓ Page layout: 8-12 pages (conference) or 15-20+ (journal)
✓ Margins: 0.75 inches top/bottom, 0.625 inches left/right
✓ Font: Times New Roman, 10-12 point
✓ Spacing: Single line spacing in column format
✓ Column format: Two-column format for conferences

CITATION REQUIREMENTS:
✓ IEEE citation format used ([1], [2], etc.)
✓ 15-30 citations expected
✓ References alphabetically organized
✓ All in-text citations have matching references

FIGURE & TABLE REQUIREMENTS:
✓ Figures numbered sequentially (Figure 1, Figure 2, etc.)
✓ Tables numbered sequentially (Table 1, Table 2, etc.)
✓ Captions provided (above tables, below figures)
✓ Referenced in text before appearance
```

**Output:** Compliance verification passed

---

### 4.5: USER APPROVAL CHECKPOINT ⚠️ HARD GATE

**This is a mandatory checkpoint. Do NOT proceed without explicit user approval.**

**Skill presents complete plan:**

```
═════════════════════════════════════════════════════════
RESEARCH PLAN - READY FOR YOUR APPROVAL
═════════════════════════════════════════════════════════

RESEARCH QUESTION:
[Your refined research question from 4.1]

PAPER OUTLINE:
[Complete outline with 2-3 sentences per section]

SOURCES (15-20 papers):
[List with summaries and relevance]

WORKFLOW APPROACH:
[Guided / Batch / Modular] 

STYLE PROFILE:
[Summary of your writing characteristics]

IEEE COMPLIANCE:
✓ Section structure verified
✓ Format requirements identified
✓ Citation style confirmed
✓ Page length guidelines set

NEXT STEPS IF APPROVED:
1. Begin Phase 5: Execution (write paper using chosen approach)
2. Upon completion, proceed to Phase 6: Verification
3. Verify AI detection < 15%
4. Fact-check all claims with citations
5. Generate final verification report
6. Deliver publication-ready paper

═════════════════════════════════════════════════════════

DOES THIS PLAN LOOK GOOD?

Options:
A) Yes, proceed to writing ✓
B) Change the research question
C) Find different sources
D) Adjust paper outline
E) Other changes (please specify)

Type: A, B, C, D, or E
```

**User Response:**

- **If A (Approved):** Proceed to Phase 5: Execution
- **If B-E (Revise):** Go back to relevant sub-step and adjust
  - B: Return to 4.1 (Research Question Refinement)
  - C: Return to 4.2 (Source Collection)
  - D: Return to 4.3 (Outline Generation)
  - E: Ask user to specify changes, return to relevant step

After revision, return to approval checkpoint for re-review.

---

## Output

When user approves plan (Option A), skill saves:

```
PLAN APPROVAL CONFIRMED
Date: [timestamp]
Status: ✅ READY FOR EXECUTION

Saved artifacts:
- research-question.txt
- outline.md
- sources-and-summaries.md
- style-profile.json
- ieee-compliance-checklist.md

All artifacts ready for Phase 5: Execution
```

## Next Phase
Once user approves plan (Option A), proceed to Phase 5: Execution.
