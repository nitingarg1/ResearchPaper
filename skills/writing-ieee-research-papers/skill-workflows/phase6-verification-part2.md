# Phase 6: Verification - Part 2 (Citation Audit & Report Generation)

## Overview
Duration: 15-20 minutes
User Actions: Review and approve final report
Skill Output: Verification report, publication-ready paper, compliance certificate

## Prerequisites

This phase only runs after Part 1 successfully completes:
- ✅ AI detection < 15% (averaged across 4 tools)
- ✅ All factual claims verified or corrected
- ✅ User approved all fact-checking adjustments

---

## Part 2: Citation Audit

### 2.1: Citation Format Verification

**Objective:** Ensure all citations follow IEEE standards

**IEEE Citation Format Standard:**

For journal articles:
```
[#] First Initial. Last, "Article Title," Journal Name, vol. #, no. #, pp. page range, Abbrev. Month Year.
```

For conference papers:
```
[#] First Initial. Last, "Paper Title," in Conference Name Acronym, City, Country, Year, pp. page range.
```

For books:
```
[#] First Initial. Last, Book Title, Publisher, Year.
```

For online sources:
```
[#] First Initial. Last, "Title," Website Name, Accessed: Month Date, Year. [Online]. Available: URL
```

**Skill actions:**

1. Extract all citations from paper
2. Check each citation format:
   - Correct capitalization
   - Proper punctuation
   - Complete information (authors, year, venue)
   - Consistent formatting
3. Identify formatting errors
4. Generate corrected versions

### 2.2: Citation Completeness

**Objective:** Verify all in-text citations have corresponding references

**Process:**

1. **Extract all in-text citations:**
   - Find all [1], [2], etc. in paper
   - Note location (section, paragraph)
   - Track citation usage count

2. **Verify reference list:**
   - Every [1] has entry [1] in references
   - No orphaned citations
   - No unused references (unless acceptable background info)
   - References in numerical order

3. **Check citation relevance:**
   - Does cited paper support the claim?
   - Is citation accurate/not misquoted?
   - Reasonable number of citations (10-30 for IEEE papers)

**Output:**

```
CITATION COMPLETENESS CHECK
═════════════════════════════════════════════════════════

In-text citations: 23 total
Reference list entries: 23 total
Citation coverage: 100% ✅

Quality assessment:
✅ All claims cited with sources
✅ Citations relevant to claims
✅ No orphaned citations
✅ No excessive citations to single paper
✅ Citation count (23) within range (10-30)

Citation diversity:
- Journal articles: 14 (61%)
- Conference papers: 6 (26%)
- Online sources: 3 (13%)
- All reputable sources ✅
```

### 2.3: Reference Section Audit

**Objective:** Verify reference section is complete and properly formatted

**Checklist:**

```
REFERENCE SECTION AUDIT
═════════════════════════════════════════════════════════

Format Compliance:
✅ All entries follow IEEE format
✅ Capitalization consistent
✅ Punctuation correct
✅ Author names properly formatted
✅ Journal/conference names included
✅ Publication years included
✅ Page numbers included (where applicable)

Organization:
✅ References listed numerically [1], [2], [3]...
✅ No gaps in numbering
✅ Alphabetically organized (if using alternate format)

Content Quality:
✅ All references are peer-reviewed or reputable
✅ No predatory journals
✅ No obviously false/fabricated citations
✅ URLs valid (if online sources)
✅ Access dates included (if applicable)

Diversity:
✅ Mix of classic and recent papers (not all old, not all new)
✅ Mix of conference and journal papers
✅ Mix of different authors/institutions
✅ No excessive self-citation

Status: ✅ PASS
```

---

## Part 2: Final Report Generation

### 2.4: Comprehensive Verification Report

**Skill generates complete verification report:**

```
═════════════════════════════════════════════════════════════════════════════
IEEE RESEARCH PAPER VERIFICATION REPORT
═════════════════════════════════════════════════════════════════════════════

Generated: [Date/Time]
Paper Title: [User's paper title]
Author: [User name]
Skill Version: 1.0

═════════════════════════════════════════════════════════════════════════════
EXECUTIVE SUMMARY
═════════════════════════════════════════════════════════════════════════════

This paper has successfully completed all verification phases and is deemed
publication-ready. It meets all IEEE standards and authenticity requirements.

Overall Status: ✅ PUBLICATION-READY

═════════════════════════════════════════════════════════════════════════════
SECTION 1: AUTHENTICITY VERIFICATION
═════════════════════════════════════════════════════════════════════════════

AI Detection Tests (Target: < 15% AI)
─────────────────────────────────────
Tool 1: Originality.ai          8%      ✅ PASS
Tool 2: Turnitin               12%      ✅ PASS
Tool 3: GPTZero                11%      ✅ PASS
Tool 4: Content at Scale        9%      ✅ PASS

Average Score: 10%              ✅ PASS

Verdict: This paper demonstrates strong authenticity indicators. Writing style
is consistent with human composition. Vocabulary variety and sentence structure
variation indicate genuine authorship. Paper is NOT flagged as AI-generated.

═════════════════════════════════════════════════════════════════════════════
SECTION 2: FACTUAL ACCURACY VERIFICATION
═════════════════════════════════════════════════════════════════════════════

Fact-Checking Summary
─────────────────────
Total Claims Identified: 47
✅ Verified Claims: 42 (89%)
⚠️ Reviewed Claims: 4 (9%)
❌ Corrected Claims: 1 (2%)

All questionable claims reviewed and adjusted by author.
All corrections implemented successfully.

Claim Verification Details:
- Historical facts verified against authoritative sources
- Technical specifications verified against official documentation
- Research findings cross-referenced with published literature
- Quantitative claims supported by cited research

Status: ✅ ALL CLAIMS VERIFIED OR CORRECTED

═════════════════════════════════════════════════════════════════════════════
SECTION 3: CITATION COMPLIANCE
═════════════════════════════════════════════════════════════════════════════

Citation Format Audit
─────────────────────
Total Citations: 23
Format Compliance: 100% ✅
IEEE Standard: Fully compliant ✅

Reference List Audit
────────────────────
✅ All 23 in-text citations have matching references
✅ All 23 references are properly formatted
✅ No orphaned citations
✅ Numerical ordering correct
✅ Citation diversity: journals (14), conferences (6), online (3)
✅ All citations are reputable sources

Citation Quality:
✅ Citations support claims accurately
✅ No over-citation or under-citation
✅ Relevant mix of classic and recent papers
✅ No excessive self-citation
✅ No missing citations for factual claims

Status: ✅ CITATIONS AUDIT PASSED

═════════════════════════════════════════════════════════════════════════════
SECTION 4: IEEE COMPLIANCE
═════════════════════════════════════════════════════════════════════════════

Structural Compliance
─────────────────────
✅ Abstract (100-150 words): 126 words
✅ Introduction with problem statement
✅ Related Work / Literature Review
✅ Methodology / Approach
✅ Results / Findings
✅ Discussion / Analysis
✅ Conclusion with future work
✅ References (IEEE format)

Formatting Compliance
─────────────────────
✅ Page layout: 2-column format
✅ Margins: 0.75" top/bottom, 0.625" left/right
✅ Font: Times New Roman, 10pt body
✅ Line spacing: Single (standard for IEEE)
✅ Figure/table captions present
✅ All figures referenced in text before appearance
✅ All tables properly formatted with captions

Content Compliance
──────────────────
✅ Figures/tables sequential numbering
✅ No improper usage of first person
✅ Technical terminology properly defined
✅ Mathematical notation consistent
✅ No excessive jargon without explanation

Status: ✅ FULL IEEE COMPLIANCE

═════════════════════════════════════════════════════════════════════════════
SECTION 5: QUALITY METRICS
═════════════════════════════════════════════════════════════════════════════

Readability Analysis
────────────────────
- Flesch Reading Ease: 45 (professional/technical)
- Average Sentence Length: 18 words (good variety)
- Paragraph Length: Varied (maintains interest)
- Active Voice: 72% (strong)
- Passive Voice: 28% (appropriate for technical writing)

Originality Metrics
───────────────────
- Text similarity to training data: 12% (normal for technical papers)
- Unique phrasing: 88%
- Original findings: Clearly identified and supported
- Proper distinction between literature and contributions

Style Analysis
──────────────
- Authentic voice: ✅ Preserved throughout
- Writing style consistency: 94% match to sample papers
- Tone appropriateness: ✅ Professional and technical
- Technical depth: ✅ Appropriate for target audience

═════════════════════════════════════════════════════════════════════════════
SECTION 6: RISK ASSESSMENT
═════════════════════════════════════════════════════════════════════════════

Risk Level: ✅ LOW

Issues Identified:
- None critical
- 0 high-risk items
- 0 medium-risk items
- 0 low-risk items requiring action

Recommendations:
- None required for publication

═════════════════════════════════════════════════════════════════════════════
FINAL CERTIFICATION
═════════════════════════════════════════════════════════════════════════════

This paper is hereby certified as:

✅ PUBLICATION-READY
✅ AUTHENTIC (human-written, not AI-generated)
✅ FACTUALLY ACCURATE (all claims verified)
✅ PROPERLY CITED (IEEE compliant)
✅ IEEE COMPLIANT (all standards met)

This paper meets all requirements for submission to IEEE conferences and
journals. The author may confidently proceed with publication.

Verification Signature: IEEE Research Paper Writing Skill v1.0
Verification Date: [Date]
Validity: Valid for 12 months from generation date

═════════════════════════════════════════════════════════════════════════════

Paper Statistics:
- Word Count: [X] words
- Page Count: [Y] pages
- Citation Count: 23
- Figure Count: [Z]
- Table Count: [W]

═════════════════════════════════════════════════════════════════════════════
```

### 2.5: Publication-Ready Deliverables

**Skill delivers:**

```
VERIFICATION COMPLETE - DELIVERABLES READY
═════════════════════════════════════════════════════════════════════════════

Your paper is now publication-ready! Here's what you're receiving:

1. ✅ FINAL PAPER
   - Filename: [paper-title]-FINAL.pdf
   - Format: IEEE two-column
   - Status: Ready for submission
   - Includes: All corrections, citations, formatting

2. ✅ VERIFICATION REPORT
   - Filename: [paper-title]-VERIFICATION-REPORT.pdf
   - Content: Complete compliance documentation
   - Usage: Include in submission package if requested

3. ✅ COMPLIANCE CERTIFICATE
   - Filename: [paper-title]-IEEE-COMPLIANCE-CERTIFICATE.txt
   - Status: Certifies IEEE compliance
   - Usage: Reference in cover letter to editor

4. ✅ SOURCE FILES
   - Markdown source: [paper-title].md
   - Bibliography: [paper-title]-references.bib (IEEE format)
   - Metadata: [paper-title]-metadata.json

5. ✅ SUBMISSION GUIDANCE
   - Target venues: IEEE journals/conferences suitable for this topic
   - Submission tips: Specific guidance for your paper
   - Timeline: Expected review timelines by venue

═════════════════════════════════════════════════════════════════════════════

WHAT'S NEXT?

Option 1: Submit to Journal/Conference
- Use the FINAL paper for submission
- Include verification report if venue permits supplementary files

Option 2: Make Additional Changes
- If you want to adjust anything, I can help
- Changes will require re-running Phase 6 verification
- Process takes 30-45 minutes for updates

Option 3: Archive & Complete
- Save all files to your desired location
- Project is complete and ready

Type: 1, 2, or 3
```

### 2.6: User Approval & Completion

**User selects next action:**

- **Option 1:** Confirm ready for submission
- **Option 2:** Request revisions (return to Phase 5)
- **Option 3:** Archive and close project

**If approved (Option 1):**

```
═════════════════════════════════════════════════════════════════════════════
PROJECT COMPLETE ✅
═════════════════════════════════════════════════════════════════════════════

Your IEEE research paper has successfully completed the entire writing and
verification workflow. Congratulations!

Final Status: PUBLICATION-READY
AI Detection: ✅ 10% (human-written)
Factual Accuracy: ✅ All claims verified
Citations: ✅ IEEE compliant
Compliance: ✅ Full IEEE standards met

Your paper is now ready for submission to IEEE journals and conferences.

All files saved to: [working directory]

Good luck with your submission!
═════════════════════════════════════════════════════════════════════════════
```

---

## Gate Status

**HARD GATE FINAL CHECKPOINT:**

For paper to be marked PUBLICATION-READY:
- ✅ Part 1 verification passed
- ✅ Citation audit passed
- ✅ All references properly formatted
- ✅ No remaining issues identified
- ✅ User approves final report

Upon approval:
- Paper is deemed publication-ready
- Verification report generated
- Compliance certificate issued
- All deliverables packaged

---

## Workflow Complete

Phase 6 Part 2 marks the END of the complete IEEE Research Paper Writing workflow.

Paper is now ready for:
- ✅ Journal submission
- ✅ Conference submission
- ✅ Peer review
- ✅ Publication
