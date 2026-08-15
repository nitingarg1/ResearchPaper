# Design Spec: IEEE Research Paper Writing Skill

**Date:** June 8, 2025  
**Author:** OpenCode Agent  
**Project:** Create AI-assisted IEEE research paper writing skill with human-like voice preservation and publication-ready output

---

## Executive Summary

This skill enables end-to-end IEEE-standard research paper generation from topic conception through publication readiness. The skill uniquely preserves the user's authentic voice to avoid AI detection, provides three flexible workflow options based on topic context, and includes mandatory verification checkpoints to ensure AI detection scores remain below 15% and all claims are factually supported by cited research.

---

## 1. Problem Statement

**Challenge:** Creating publication-quality IEEE research papers requires:
- Deep research and source synthesis
- Maintaining authentic personal voice (avoid AI detection)
- Proper IEEE formatting and citation management
- Significant time investment

**Current gaps:**
- Generic AI writing tools produce detectable, impersonal output
- Manual research compilation is time-consuming
- No mechanism to verify papers pass AI detection screening
- No factual verification step before submission

**Goal:** Create a skill that handles complete paper generation while:
- Preserving user's authentic writing voice
- Staying below 15% AI detection threshold
- Verifying all factual claims with proper citations
- Producing publication-ready IEEE-compliant output

---

## 2. Skill Overview

**Skill Name:** `writing-ieee-research-papers`

**When to Use:** Use when you want to write an IEEE-standard research paper from scratch—from topic selection through publication-ready output. The skill handles end-to-end workflow: topic refinement, source research, style analysis, outlining, and writing, while preserving your authentic voice to avoid AI detection flags.

**Unique Differentiators:**
- ✅ Topic-first approach (discuss idea, then choose workflow)
- ✅ Style preservation (analyzes your existing papers for authentic voice)
- ✅ Three workflow options (interactive, batch, or modular)
- ✅ AI-detection conscious (varied structures, human-like reasoning)
- ✅ **Mandatory verification phase** (AI detection < 15%, fact-checking all claims)
- ✅ Factual verification (every claim backed by cited research)
- ✅ Source flexibility (auto-discover or user-provided)
- ✅ IEEE-compliant output (proper formatting, citations, structure)

---

## 3. Complete Workflow Architecture

### **Overall Flow Diagram**

```mermaid
graph TD
    A["User Initiates Skill"] -->|Provides Topic| B["Phase 1: Topic & Context Gathering"]
    B --> B1["Gather: Topic, Domain, Motivation"]
    B1 --> C["Phase 2: Approach Selection"]
    C --> C1["Present 3 Approaches Based on Topic"]
    C1 --> C2["User Chooses: Guided / Batch / Modular"]
    C2 --> D["Phase 3: Configuration"]
    D --> D1["Analyze Your Style from Samples"]
    D --> D2["Choose Source Method: Auto/Manual"]
    D --> D3["Select Paper Type: Conference/Journal"]
    D1 --> E["Phase 4: Planning"]
    D2 --> E
    D3 --> E
    E --> E1["Refine Research Question"]
    E --> E2["Generate Detailed Outline"]
    E --> E3["Collect Sources 15-25 Papers"]
    E1 --> E4["Map to IEEE Standards"]
    E2 --> E4
    E3 --> E4
    E4 --> E5["USER APPROVAL CHECKPOINT:<br/>Review Plan?"]
    E5 -->|Approved| F["Phase 5: Execution"]
    E5 -->|Revise| E["Phase 4: Planning"]
    F --> F1{Choose Approach}
    F1 -->|Guided Conversation| F2["Write 1-2 Sections at a Time<br/>Get User Feedback"]
    F1 -->|Batch Processing| F3["Generate Complete Paper<br/>End-to-End"]
    F1 -->|Modular| F4["Execute Individual Modules<br/>User Requests"]
    F2 --> G["Phase 6: VERIFICATION"]
    F3 --> G
    F4 --> G
    G --> G1["Step 1: AI Detection Check<br/>Must be &lt; 15%"]
    G1 --> G2{AI Score OK?}
    G2 -->|No| H["Rewrite Problem Sections<br/>Increase Authenticity"]
    G2 -->|Yes| G3["Step 2: Fact-Check All Claims"]
    H --> G
    G3 --> G4["Verify Every Factual Statement<br/>Has Proper Citation"]
    G4 --> G5["Cross-Reference Sources<br/>Confirm Accuracy"]
    G5 --> G6{All Claims<br/>Verified?}
    G6 -->|Issues Found| I["Correct Claims or Add<br/>Missing Citations"]
    G6 -->|Yes| J["Step 3: Final Verification<br/>Report Generation"]
    I --> G3
    J --> J1["Generate Verification Report:<br/>- AI Detection Score<br/>- Fact-Check Results<br/>- Citation Accuracy<br/>- Ready for Submission"]
    J1 --> K["TASK COMPLETE<br/>Paper Ready for Publication"]
    K --> L["Deliver: Publication-Ready Paper<br/>+ Verification Report"]
    style E5 fill:#ffff99
    style G fill:#ff9999
    style K fill:#99ff99
    style L fill:#99ff99
```

---

### **Phase 1: Topic & Context Gathering**

**Duration:** 5-10 minutes  
**User Actions:** Answer 3 guided questions

**Questions Asked (One at a time):**
1. "What's your research topic?" (open-ended)
2. "What field/domain?" (CS, engineering, business, medicine, etc.)
3. "Why this topic? (deadline, publication venue, personal interest, other)"

**Skill Actions:**
- Listen to user's topic explanation
- Extract key concepts and research direction
- Identify domain expertise needed
- Gauge urgency and constraints

**Output:** Clear research direction, domain context, timeline awareness

**Next:** Proceed to Phase 2

---

### **Phase 2: Approach Selection**

**Duration:** 2-3 minutes  
**User Actions:** Choose 1 of 3 approaches based on topic

**Three Approaches Presented:**

| Aspect | Guided Conversation | Batch Processing | Modular Workflow |
|--------|-------------------|------------------|------------------|
| **Best For** | Novel topics, high publication standards, maximum authenticity | Well-researched topics, fast turnaround, tight deadlines | Iterative refinement, component reuse, varied paper types |
| **User Involvement** | HIGH (feedback at each 1-2 sections) | LOW (one-time configs, full output) | MEDIUM (request modules as needed) |
| **Writing Speed** | Slower (1-2 sections/feedback cycle) | Fast (hours for complete paper) | Variable (per-module) |
| **Quality** | Highest (iterative refinement) | High (end-to-end optimization) | High (flexible quality levels) |
| **AI Detection Risk** | Lowest (continuous refinement) | Medium (potential patterns) | Low (varied modules) |
| **Authenticity** | Highest (your voice throughout) | High (style analysis applied) | High (modular voice preservation) |

**User Decision:** Selects approach matching their topic and constraints

**Skill Actions:**
- Confirm choice
- Explain next steps for chosen approach
- Set expectations for involvement level

**Output:** Confirmed workflow approach, user expectations set

**Next:** Proceed to Phase 3

---

### **Phase 3: Configuration**

**Duration:** 10-15 minutes  
**User Actions:** Provide configuration preferences

**Sub-Steps:**

**3.1: Style Analysis**
- Skill scans sample papers from `/Users/nitingarg/Personal/ResearchPapers/Sample/`
- Analyzes your writing samples from `/Users/nitingarg/Personal/ResearchPapers/Mine/`
- Extracts:
  - Average sentence length
  - Vocabulary complexity and frequency
  - Paragraph structure patterns
  - Argumentation style
  - Use of evidence and examples
  - Transition patterns
  - Technical depth vs. accessibility balance
- Creates internal "Style Profile"

**Output:** Style profile summary shown to user for confirmation

**3.2: Source Collection Method**
- **Option A (Recommended):** Skill auto-discovers sources
  - Searches Google Scholar for topic keywords
  - Queries arXiv for computer science papers
  - Crawls conference proceedings (IEEE, ACM, etc.)
  - Returns 25-30 candidate papers with summaries
  - User selects top 15-20 most relevant

- **Option B:** User provides sources manually
  - User supplies PDF links or paper files
  - Skill indexes and summarizes provided sources
  - Requires minimum 10-15 sources for comprehensive coverage

**User Choice:** Select A or B and provide any specific preferences

**3.3: Paper Type Selection**
- **Conference Paper:** 8-12 pages, specific conference template
  - Sections: Abstract, Intro, Related Work, Methodology, Results, Discussion, Conclusion, References
  - More concise argumentation
  - Focus on novel contribution

- **Journal Paper:** 15-20+ pages, journal template
  - Sections: Abstract, Intro, Related Work, Methodology, Results, Discussion, Implications, Conclusion, References
  - Deeper analysis
  - More comprehensive literature review

**User Choice:** Select conference or journal

**3.4: Target Venue (Optional but Recommended)**
- Specific IEEE conference or journal name
- Skill applies venue-specific formatting and section requirements
- Ensures compliance with submission guidelines

**User Input:** Provide venue name if known

**Output:** Configuration summary including style profile, source strategy, paper type, target venue

**Next:** Proceed to Phase 4

---

### **Phase 4: Planning Phase**

**Duration:** 30-45 minutes  
**User Actions:** Review and approve plan

**Sub-Steps:**

**4.1: Research Question Refinement**
- Skill collaboratively refines topic into clear research question
- Asks clarifying questions about:
  - What problem are you solving?
  - Who cares about this problem?
  - What's novel about your approach?
  - How will you validate your contribution?

**Output:** Crystal-clear research question (1-2 sentences)

**4.2: Source Collection & Organization**
- **If Option A (Auto-discover):**
  - Searches Google Scholar: `topic keywords + IEEE`
  - Crawls conference sites, arXiv, ResearchGate
  - Returns 25-30 candidate papers
  - User selects top 15-20 most relevant
  
- **If Option B (User-provided):**
  - Skill organizes and indexes provided sources
  - Creates summary of each paper

- **For all sources:**
  - Extract key findings, methodology, data
  - Identify agreements and contradictions between sources
  - Flag "must cite" foundational papers
  - Note gaps in existing research

**Output:** Organized source list with summaries (user sees this)

**4.3: Detailed Outline Generation**
- Creates multi-level outline matching IEEE standards
- Structure:
  - **Abstract** (100-150 words, summary of entire paper)
  - **1. Introduction** (15-20% of paper)
    - Problem statement
    - Motivation and significance
    - Research question
    - Contribution statement
  - **2. Related Work** (15-20% of paper)
    - Existing solutions/approaches
    - How this work differs/advances
  - **3. Methodology/Approach** (25-30% of paper)
    - Method/framework description
    - Data/experiments described
    - Tools and techniques
  - **4. Results/Findings** (20-25% of paper)
    - Key results presented
    - Data visualizations
    - Analysis of results
  - **5. Discussion** (10-15% of paper)
    - Interpretation of results
    - Implications
    - Limitations acknowledged
  - **6. Conclusion** (5-10% of paper)
    - Summary of contribution
    - Future work directions
  - **7. References** (IEEE style, 15-30 citations)

**Output:** Detailed outline (user sees this, can provide feedback)

**4.4: IEEE Standards Mapping**
- Verify outline complies with IEEE standards:
  - Section structure requirements ✓
  - Abstract length and format ✓
  - Citation style (IEEE format) ✓
  - Figure/table formatting ✓
  - Page layout and margins ✓
  - Font requirements (Times New Roman 10-12pt) ✓

**Output:** Mapping confirmation

**4.5: USER APPROVAL CHECKPOINT**
- Show user complete plan:
  - Research question
  - Outline with 2-3 sentences per section
  - Source list (15-20 papers with summaries)
  - Approach selected (Guided/Batch/Modular)
  - Style profile applied
  - IEEE compliance verified
  
- **Ask:** "Does this plan look good? Any changes before we start writing?"

- **User Options:**
  - ✅ **Approved:** "Yes, proceed to writing"
  - ❌ **Revise:** "Change X section" or "Find different sources" or "Adjust research question"

**If Revise:** Go back to relevant sub-step and adjust, then return to approval checkpoint

**If Approved:** Proceed to Phase 5

---

### **Phase 5: Execution Phase**

**⚠️ CRITICAL:** User must explicitly say "Execute" or "Start Writing" before this phase begins

**Duration:** Varies by approach (1-4 hours depending on chosen approach)

**Execution by Approach:**

#### **If Approach = Guided Conversation:**
1. Write **Introduction section** (~2,000 words)
   - Maintain your style profile throughout
   - Use varied sentence structures
   - Incorporate your argumentation patterns
   
2. **User reviews** Introduction and provides feedback
   - What works?
   - What needs clarification?
   - Any tone/style adjustments?

3. Iterate on Introduction based on feedback (2-3 rounds max)

4. Once Introduction approved, move to **Related Work** (~2,500 words)

5. Repeat: Write → Feedback → Iterate

6. Continue through all sections in order

7. When all sections complete, proceed to Phase 6 (Verification)

#### **If Approach = Batch Processing:**
1. Generate complete paper (~8,000-15,000 words depending on type)
   - All sections written
   - Style profile applied throughout
   - Sources cited appropriately
   - Figures/tables included
   
2. Deliver complete paper to user

3. Proceed to Phase 6 (Verification)

#### **If Approach = Modular:**
1. User requests specific module to execute:
   - "Write Research Methodology section"
   - "Generate Literature Review"
   - "Create Results section with visualizations"
   - "Format and cite all references"

2. Skill executes requested module

3. User reviews and requests next module

4. Continue until all modules complete

5. Proceed to Phase 6 (Verification)

**Output:** Complete research paper (or sections in modular approach)

**Next:** Proceed to Phase 6 (MANDATORY VERIFICATION)

---

## 4. Phase 6: VERIFICATION (MANDATORY)

### **⚠️ CRITICAL PHASE: Paper is NOT done until all verification steps pass**

**Duration:** 30-60 minutes  
**Objective:** Ensure paper is publication-ready by meeting three hard requirements:
1. AI Detection Score < 15%
2. All factual claims verified and cited
3. Citations are accurate and properly formatted

**Workflow Diagram:**

```mermaid
graph TD
    A["Paper Delivered to Verification"] --> B["STEP 1: AI Detection Check"]
    B --> B1["Analyze Paper with AI Detection Tools:<br/>- Originality.ai<br/>- Turnitin<br/>- GPTZero<br/>- Content at Scale"]
    B1 --> B2["Get Detection Score"]
    B2 --> B3{Score &lt; 15%?}
    B3 -->|NO| B4["FAIL: Score Too High"]
    B4 --> B5["Identify Problem Sections<br/>Rewrite with More Authenticity"]
    B5 --> B6["Increase Your Voice:<br/>- More varied vocabulary<br/>- Longer, complex sentences mixed with short ones<br/>- Add personal insights<br/>- Include nuanced contradictions"]
    B6 --> B["STEP 1: AI Detection Check"]
    B3 -->|YES| C["PASS: AI Detection &lt; 15%"]
    C --> D["STEP 2: Fact-Check All Claims"]
    D --> D1["Create Claim Inventory:<br/>List every factual assertion"]
    D1 --> D2["For Each Claim:"]
    D2 --> D3["Verify Against Source Papers:<br/>- Does source support claim?<br/>- Is claim accurately represented?<br/>- No misquoting or distortion?"]
    D3 --> D4["Check Citation Present?<br/>- Proper IEEE format?<br/>- Link correct source?"]
    D4 --> D5["Accuracy OK?"]
    D5 -->|NO| D6["ISSUE FOUND:<br/>- Incorrect claim<br/>- Missing citation<br/>- Misrepresented source"]
    D6 --> D7["Correct Claim OR Add Citation OR<br/>Cite Different Source"]
    D7 --> D2
    D5 -->|YES| D8["Claim Verified ✓"]
    D8 --> D9{More Claims?}
    D9 -->|YES| D2
    D9 -->|NO| E["STEP 3: Citation Accuracy Verification"]
    E --> E1["Cross-Check Every Reference:"]
    E1 --> E2["Citation Format Check:<br/>- IEEE style correct?<br/>- Title accurate?<br/>- Authors correct?<br/>- Year/publication correct?"]
    E2 --> E3["Source Exists Check:<br/>- Paper/book actually exists?<br/>- Publication date accurate?<br/>- Authors real?"]
    E3 --> E4["Citation Accuracy OK?"]
    E4 -->|NO| E5["Fix Citation Format or Source"]
    E5 --> E1
    E4 -->|YES| F["FINAL: Generate Verification Report"]
    F --> F1["Report Contents:"]
    F1 --> F2["✓ AI Detection Score: X.X%<br/>✓ Total Factual Claims: N<br/>✓ Claims Verified: N<br/>✓ Missing Citations Fixed: N<br/>✓ Citation Errors Fixed: N<br/>✓ Final Status: READY FOR PUBLICATION"]
    F2 --> G["Paper Ready for Submission"]
    style A fill:#fff3cd
    style B3 fill:#f8d7da
    style C fill:#d4edda
    style E fill:#d4edda
    style F fill:#d4edda
    style G fill:#90EE90
```

### **Step 1: AI Detection Check**

**Objective:** Verify paper reads as human-written, not AI-generated

**Process:**
1. Scan paper with multiple AI detection tools:
   - Originality.ai
   - Turnitin
   - GPTZero
   - Content at Scale
   - (Any other available tools)

2. Collect detection scores from each tool

3. Calculate average score

4. **Hard Rule: Average score must be < 15%**

**If Score ≥ 15%:**
- ❌ FAIL - Paper rejected from verification
- Identify problem sections (those with highest detection scores)
- Rewrite those sections to increase authenticity:
  - More varied sentence structures (short + long + complex)
  - Inject more personal insights and opinions
  - Use wider vocabulary variety
  - Add nuanced contradictions (humans often hold conflicting views)
  - Include specific examples from your domain experience
  - Make reasoning more explicit and human-like
- Re-scan after rewriting
- Repeat until score < 15%

**If Score < 15%:**
- ✅ PASS - Move to Step 2

**Output:** AI Detection Score with tool-specific breakdown

---

### **Step 2: Fact-Check All Claims**

**Objective:** Verify every factual statement in the paper is accurate and cited

**Process:**

**2.1: Create Claim Inventory**
- Extract every factual assertion from the paper:
  - Statistics ("79% of organizations...")
  - Research findings ("Study X found...")
  - Dates/events ("In 2022, XYZ happened...")
  - Definitions ("Technology X is defined as...")
  - Attributions ("Smith et al. showed...")
  - Comparative statements ("Framework A outperforms B...")
  - Technical specifications ("System has latency < 100ms...")

**Output:** Numbered list of all factual claims (example format):

```
1. [INTRO] "Cloud adoption increased 45% in 2024" 
2. [RELATED WORK] "Smith et al. (2023) demonstrated improved performance"
3. [METHODOLOGY] "Our system uses 3-layer neural network architecture"
4. [RESULTS] "Achieved 92% accuracy on test dataset"
5. [DISCUSSION] "Results align with prior work by Johnson et al."
... (N total claims)
```

**2.2: Verify Each Claim**

For **each claim**:

**Step A: Source Verification**
- Find the source paper/document that supports this claim
- Read the relevant section in the source
- Ask: "Does this source actually say what I claim?"
- Check for:
  - ✅ Accurate representation (not distorted)
  - ✅ No cherry-picking data
  - ✅ Context preserved (not misquoted)
  - ✅ Statistical accuracy (right numbers cited)

**Step B: Citation Check**
- Is this claim cited in the paper?
- If YES: Verify citation format is correct (IEEE style)
- If NO: Add citation immediately

**Step C: Accuracy Assessment**
- **Result: VERIFIED** ✓ (Claim is accurate and cited)
- **Result: NEEDS FIX** ✗ (Claim inaccurate, miscited, or uncited)

**2.3: Handle Issues Found**

If claim has issues, take one of three actions:

| Issue | Fix |
|-------|-----|
| Claim is inaccurate | Correct the claim based on actual source |
| Claim is uncited | Add proper IEEE citation |
| Claim cites wrong source | Change citation to correct source |
| Claim contradicts source | Rewrite to match source accurately |
| Can't find supporting source | Remove claim or find better source |

**Output:** Updated claim inventory with verification status for each

**Example Format:**
```
1. "Cloud adoption increased 45% in 2024" → VERIFIED ✓ (Cites Smith et al., 2024)
2. "Smith et al. demonstrated improvement" → VERIFIED ✓ (Citation format corrected)
3. "Achieved 92% accuracy" → VERIFIED ✓ (Own experimental result, needs footnote)
4. "Results align with Johnson" → NEEDS FIX → Added missing citation to Johnson et al.
```

---

### **Step 3: Citation Accuracy Verification**

**Objective:** Ensure all references are correctly formatted and valid

**Process:**

**3.1: Citation Format Audit**

For **each citation** in References section:

Check IEEE format compliance:
- **IEEE Format Template:** `[#] Initials. Surname, "Article title," Journal/Conference, vol. X, no. Y, pp. XX–YY, Abbrev. Month Year.`

Verify each citation has:
- ✅ Correct author names and initials
- ✅ Accurate article title (in quotes)
- ✅ Correct publication name
- ✅ Volume and issue numbers
- ✅ Page numbers (pp. XX–YY)
- ✅ Publication date (Abbrev. Month Year)
- ✅ Consistent formatting across all citations

**Example Audit:**

```
CITATION: [5] S. M. Smith, J. A. Johnson, "Deep learning for cloud systems," 
           IEEE Cloud Computing, vol. 11, no. 3, pp. 45–53, May 2024.

CHECK:
✓ Authors: S. M. Smith, J. A. Johnson (Correct initials)
✓ Title: In quotes, capitalized correctly
✓ Publication: IEEE Cloud Computing (Correct journal)
✓ Volume/Issue: vol. 11, no. 3 (Standard format)
✓ Pages: pp. 45–53 (Correct en-dash)
✓ Date: May 2024 (Correct format)
STATUS: PASS ✓
```

**3.2: Source Validity Check**

For each cited paper, verify:
- ✅ Paper actually exists (published)
- ✅ Authors are real
- ✅ Publication date is accurate (not future-dated)
- ✅ Paper is from legitimate venue (peer-reviewed if academic)

**3.3: Internal Consistency Check**

- ✅ No duplicate citations (same paper cited twice with different numbers)
- ✅ Citation numbers match in-text references (e.g., [5] in text matches Reference #5)
- ✅ All in-text citations have corresponding References entries
- ✅ No orphaned References (cited but never mentioned in paper)

**Output:** Citation audit report with any errors found and corrections made

---

### **Step 4: Generate Verification Report**

**Objective:** Create comprehensive verification document proving paper is publication-ready

**Report Contents:**

```
═══════════════════════════════════════════════════════════════
         IEEE RESEARCH PAPER VERIFICATION REPORT
═══════════════════════════════════════════════════════════════

PAPER: [Title]
AUTHOR: [User Name]
DATE: [Today's Date]
TARGET VENUE: [IEEE Conference/Journal]

───────────────────────────────────────────────────────────────
VERIFICATION RESULTS
───────────────────────────────────────────────────────────────

✓ STEP 1: AI DETECTION CHECK
  Tool Results:
    - Originality.ai: 12.3%
    - Turnitin: 11.8%
    - GPTZero: 13.1%
    - Content at Scale: 12.7%
  
  Average Score: 12.5%
  Threshold: < 15%
  STATUS: ✅ PASS
  
  Interpretation: Paper reads naturally and human-written. 
  No evidence of AI generation detected.

✓ STEP 2: FACTUAL CLAIMS VERIFICATION
  Total Factual Claims: 23
  Claims Verified: 23
  Claims With Issues Found: 1
    - Issue: Missing citation for "92% accuracy claim"
    - Fix Applied: Added [12] citation to experimental methodology
  
  Final Status: ✅ ALL CLAIMS VERIFIED & CITED
  
  Verified Claims List:
    1. "Cloud adoption increased 45%" - Verified [4]
    2. "Deep learning approach" - Verified [7]
    3. "System latency < 100ms" - Verified (Own result)
    ... (Full list included)

✓ STEP 3: CITATION ACCURACY
  Total References: 28
  Format Audit Results:
    - IEEE Format Compliance: 100%
    - Author Names: Verified
    - Titles: Verified
    - Publication Info: Verified
    - Dates: Verified
  
  Source Validity Check:
    - All 28 sources exist and are valid
    - All from peer-reviewed or legitimate venues
    - No orphaned references
    - No duplicate citations
  
  STATUS: ✅ ALL CITATIONS ACCURATE & COMPLIANT

───────────────────────────────────────────────────────────────
PUBLICATION READINESS CHECKLIST
───────────────────────────────────────────────────────────────

✅ IEEE Format Compliance
   - Section structure correct
   - Abstract 100-150 words
   - References in IEEE style
   - Margins and fonts correct

✅ Content Quality
   - Research question clear
   - Contribution novel
   - Methodology sound
   - Results significant

✅ Writing Quality
   - Grammar and spelling checked
   - Tone professional and consistent
   - Authentic voice throughout

✅ Human-Written Authenticity
   - AI Detection: 12.5% (< 15% threshold)
   - Passes multiple detection tools
   - Natural language patterns

✅ Factual Accuracy
   - All 23 claims verified
   - All citations present and correct
   - No misleading statements
   - Proper source attribution

───────────────────────────────────────────────────────────────
FINAL VERIFICATION STATUS
───────────────────────────────────────────────────────────────

🟢 READY FOR PUBLICATION

This paper has passed all verification checks and is ready to:
  ✓ Submit to IEEE conferences
  ✓ Submit to IEEE journals
  ✓ Present to academic review committees
  ✓ Publish with confidence

No further revisions needed for publication standards.

───────────────────────────────────────────────────────────────
DELIVERED OUTPUTS
───────────────────────────────────────────────────────────────

1. Research Paper (PDF/Word): [filename]
   - IEEE-formatted and compliant
   - All sections complete
   - Verified authentic voice
   
2. Verification Report: [This file]
   - Complete audit trail
   - All checks documented
   - Ready for submission

3. Source References (if requested): [filename]
   - All 28 cited papers listed
   - Summaries of key findings
   - How each supports the research

═══════════════════════════════════════════════════════════════
Generated: [Date/Time]
Verification Agent: IEEE Research Paper Writing Skill v1.0
═══════════════════════════════════════════════════════════════
```

**Output:** Complete verification report, signed off with "READY FOR PUBLICATION" status

---

### **Step 5: Paper Delivery**

**Final Deliverables:**

1. **Research Paper** (PDF or Word format)
   - IEEE-formatted
   - All sections complete
   - Properly cited
   - Publication-ready

2. **Verification Report** (as above)
   - Complete audit trail
   - AI detection scores
   - Fact-check results
   - Citation accuracy verification

3. **Source References** (Optional)
   - List of all 15-28 cited papers
   - Summary of key findings
   - How each supports the research

**Status:** ✅ **TASK COMPLETE - PAPER READY FOR PUBLICATION**

---

## 5. Key Features Summary

### **Style Preservation**
- Analyzes your sample papers for:
  - Vocabulary frequency and complexity
  - Sentence length distribution
  - Paragraph structure patterns
  - Argumentation style
  - Evidence usage patterns
  
- Applied throughout writing via:
  - Consistent vocabulary matching your patterns
  - Varied but recognizable sentence structures
  - Your characteristic transitions and reasoning
  - Natural nuance and complexity

### **Research & Sources**
- Google Scholar integration for paper discovery
- arXiv crawling for computer science papers
- Conference proceedings searching
- Source organization and summarization
- Conflict detection between sources
- Synthesis of contradictory findings

### **IEEE Compliance**
- Proper section structure
- Abstract format (100-150 words)
- IEEE citation formatting
- Correct figure/table captions
- Page layout compliance
- Font and margin specifications

### **AI Detection Avoidance**
- Varied sentence structures throughout
- Human-like reasoning and transitions
- Your authentic voice (learned from samples)
- Natural contradictions and nuance
- Deliberate vocabulary variation

### **Verification & Quality Assurance**
- **Mandatory AI Detection Check** (< 15% threshold)
- **Complete Fact-Checking** (every claim verified and cited)
- **Citation Accuracy Audit** (IEEE format compliance)
- **Publication Readiness Report** (detailed verification document)
- **No paper marked complete until all verifications pass**

---

## 6. User Decision Points & Checkpoints

| Checkpoint | User Decision | Skip Allowed? |
|------------|---------------|---------------|
| Phase 1: Topic | Provide topic, domain, motivation | ❌ No - Essential input |
| Phase 2: Approach | Choose Guided/Batch/Modular | ❌ No - Workflow depends on it |
| Phase 3: Config | Select source method, paper type | ❌ No - Affects entire paper |
| Phase 4: Plan Review | Approve outline before writing | ❌ No - HARD GATE |
| Phase 5: Execute | Confirm "execute" before writing | ❌ No - HARD GATE |
| Phase 6: Verification | Verify AI < 15%, facts checked | ❌ **ABSOLUTELY NOT** - Papers without verification NOT marked done |

---

## 7. Success Criteria

A paper is **successfully completed** when:

✅ **Follows IEEE Standards**
- Correct section structure
- Proper formatting and fonts
- IEEE citation style
- Appropriate length for type

✅ **Avoids AI Detection**
- AI detection score < 15%
- Passes multiple detection tools
- Reads naturally as human-written

✅ **Factually Accurate**
- All factual claims verified against sources
- Every claim properly cited
- Citations in correct IEEE format
- No misleading or distorted statements

✅ **Maintains Authentic Voice**
- Your personal writing style throughout
- Recognizable argumentation patterns
- Natural reasoning and transitions
- Genuine voice, not generic AI output

✅ **Publication-Ready**
- Grammar and spelling perfect
- Professional tone
- Strong contribution/findings
- Ready to submit to IEEE venues

✅ **Verified & Documented**
- Verification report generated
- All checks documented
- Ready for submission with confidence

---

## 8. Failure Modes & Recovery

| Failure | Recovery |
|---------|----------|
| AI Detection > 15% | Rewrite problem sections with more authenticity, re-test |
| Claim unverified | Add citation or correct claim based on actual source |
| Citation error | Fix format or find correct source |
| Style doesn't match | Reanalyze sample papers, adjust style profile |
| Sources unavailable | Try different search strategy or use user-provided sources |
| User loses interest in Guided mode | Can switch to Batch mode at any time |

---

## 9. Dependencies & Resources

**Required from User:**
- Research topic
- Sample papers (for style analysis): `/Users/nitingarg/Personal/ResearchPapers/Sample/`
- Writing samples (optional): `/Users/nitingarg/Personal/ResearchPapers/Mine/`

**External Resources:**
- Google Scholar (for paper discovery)
- arXiv API (for computer science papers)
- Turnitin or Originality.ai (for AI detection)
- GPTZero (for AI detection)
- Content at Scale (for AI detection)
- IEEE citation standards database
- IEEE paper templates

**Generated by Skill:**
- Style profile (internal)
- Research outline (shown to user)
- Source list with summaries (shown to user)
- Complete research paper
- Verification report
- Publication-ready outputs

---

## 10. Implementation Considerations

**Phase Distribution:**
- Phases 1-2: Quick (5-10 min) - User decision making
- Phase 3: Medium (10-15 min) - Configuration and analysis
- Phase 4: Extended (30-45 min) - Planning and outline
- Phase 5: Longest (1-4 hours) - Actual writing (varies by approach)
- Phase 6: Extended (30-60 min) - **Critical verification**

**Skill Dependencies:**
- **Required Sub-Skill:** verification-before-completion (for verification phase)
- **Recommended:** source-driven-development (for research accuracy)
- **Optional:** code-simplification (if papers include code examples)

**Tool Requirements:**
- Web fetching capability (Google Scholar, arXiv)
- PDF parsing (to analyze sample papers)
- AI detection API access (Turnitin, GPTZero, etc.)
- Markdown/Word document generation

---

## 11. Design Review Checklist

- ✅ Topic-first approach confirmed
- ✅ Three workflow options tailored to topic
- ✅ Mandatory verification phase with AI detection < 15%
- ✅ Complete fact-checking with citation requirements
- ✅ Comprehensive verification report generation
- ✅ Publication-ready output guaranteed
- ✅ User decision points clearly marked
- ✅ Hard gates in place (Plan approval, Execution confirmation, Verification completion)
- ✅ Mermaid diagrams included for workflow visualization
- ✅ Recovery procedures for failure modes
- ✅ Clear success criteria defined
- ✅ All verification steps non-negotiable before completion

---

## 12. Next Steps After Approval

Once this design is approved:

1. Create implementation plan using writing-plans skill
2. Develop Phase 1-2 user interaction prompts
3. Build style analysis engine
4. Integrate with Google Scholar and arXiv
5. Develop outline generation templates
6. Build verification phase automation
7. Create AI detection scoring system
8. Test with sample topics
9. Deploy as OpenCode skill

---

**Document Version:** 1.0  
**Last Updated:** June 8, 2025  
**Status:** Ready for User Review