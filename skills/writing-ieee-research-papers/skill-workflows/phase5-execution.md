# Phase 5: Execution

## Overview
Duration: 1-4 hours (varies by approach)
User Actions: Confirm "execute", provide feedback (guided mode only)
Skill Output: Complete research paper or paper sections

## ⚠️ EXECUTION GATE: User Must Confirm "Execute"

**BEFORE starting this phase, the skill must get explicit confirmation:**

```
You're about to proceed to paper writing. This is the execution phase.

Current Plan:
- Approach: [Guided / Batch / Modular]
- Sources: [N papers]
- Outline: [sections]
- Style Profile: Applied

Are you ready to execute? 

Type "Execute" or "Start Writing" to begin, or "Back" to return to planning.
```

**Only proceed if user types: "Execute" or "Start Writing"**

---

## Execution by Approach

### IF APPROACH = "Guided Conversation"

**Overview:** Skill writes 1-2 sections at a time, user provides feedback, iterate

**Process:**

#### Section 1: Introduction

1. **Skill writes Introduction** (~2,000 words)
   - Problem motivation
   - Why it matters
   - Research question
   - Contribution statement
   - Paper organization
   
   - Applies user's style profile throughout:
     - Matching vocabulary patterns
     - Using characteristic sentence structures
     - Employing user's argumentation style
     - Maintaining their tone and voice

2. **User reviews** Introduction and provides feedback:
   ```
   Please review the Introduction section:
   
   [INTRODUCTION TEXT HERE]
   
   Feedback questions:
   - Does this capture the problem well?
   - Is the motivation clear?
   - Does it feel like your writing?
   - Any tone or style adjustments?
   - Content changes needed?
   
   Please provide your feedback, or type "Approve" to move forward.
   ```

3. **Skill iterates** based on feedback (max 2-3 rounds)
   - Adjust tone/style
   - Clarify sections
   - Add/remove content
   - Re-present revised version

4. **Once approved**, move to next section

#### Section 2: Related Work

1. **Skill writes Related Work** (~2,500 words)
   - Overview of existing approaches
   - Taxonomy of solutions
   - How your work differs
   - Gap identification

2. **User reviews and provides feedback**

3. **Skill iterates if needed**

4. **Once approved**, move to next section

#### Continue for all sections:
- Methodology (~2,500 words)
- Results (~2,000 words)
- Discussion (~1,500 words)
- Conclusion (~1,000 words)
- References (IEEE formatted, 15-30)

**Total time:** 3-4 hours (including feedback cycles)

**Output:** Complete paper with all sections approved

---

### IF APPROACH = "Batch Processing"

**Overview:** Skill generates complete paper end-to-end, minimal user interruption

**Process:**

1. **Skill generates complete paper** (~8,000-15,000 words depending on type)
   
   - Writes all sections in sequence:
     - Abstract (100-150 words)
     - Introduction
     - Related Work
     - Methodology
     - Results
     - Discussion
     - Conclusion
     - References
   
   - Applies style profile throughout entire paper
   - Ensures IEEE compliance and formatting
   - Incorporates all sources with proper citations
   - Generates figures/tables with captions

2. **Skill presents complete paper to user:**
   ```
   ═══════════════════════════════════════════════════════════
   COMPLETE PAPER GENERATED
   ═══════════════════════════════════════════════════════════
   
   Title: [User's paper title]
   Length: [X pages]
   Word count: [Y words]
   Sources cited: [Z]
   
   [COMPLETE PAPER TEXT]
   
   Paper Status: Ready for Phase 6: Verification
   
   Proceed to verification? Type "Verify" or "Review First"
   ```

3. **User may request changes** before verification:
   - If "Review First": User provides feedback, skill iterates
   - If "Verify": Skip to Phase 6

**Total time:** 1-2 hours

**Output:** Complete paper ready for verification

---

### IF APPROACH = "Modular Workflow"

**Overview:** User requests specific modules, skill executes them one at a time

**Available Modules:**

1. **Research Module** - Deep dive into sources
2. **Outline Module** - Detailed structured outline
3. **Section Writer** - Write specific sections (choose which)
4. **Style Application** - Apply your voice throughout
5. **Formatter** - Apply IEEE formatting and citations
6. **Integration** - Combine all modules into final paper

**Process:**

1. **User requests module:**
   ```
   Which module would you like me to execute next?
   
   Available:
   1. Research - Deep analysis of sources
   2. Outline - Detailed section outline
   3. Introduction Section - Write intro (~2,000 words)
   4. Related Work Section - Write lit review (~2,500 words)
   5. Methodology Section - Write methodology (~2,500 words)
   6. Results Section - Write results (~2,000 words)
   7. Discussion Section - Write discussion (~1,500 words)
   8. Conclusion Section - Write conclusion (~1,000 words)
   9. Formatter - Apply IEEE style and citations
   
   Type module number to execute.
   ```

2. **Skill executes requested module**

3. **Module output delivered:**
   ```
   ═════════════════════════════════════════════════════════
   [MODULE NAME] COMPLETE
   ═════════════════════════════════════════════════════════
   
   [MODULE OUTPUT]
   
   Save this section? Type "Save" or request revision.
   ```

4. **User confirms or requests revision**

5. **Repeat until all desired modules complete**

6. **Integration step:**
   - Skill combines all saved modules into complete paper
   - Applies formatting, citations, final polish
   - Delivers complete paper

**Total time:** 2-3 hours (variable based on module selection)

**Output:** Complete paper with modular components

---

## General Writing Guidelines (All Approaches)

**Style Profile Application:**
- Match user's vocabulary complexity and frequency
- Use user's characteristic sentence structures
- Employ user's argumentation patterns
- Maintain user's authentic tone throughout
- Include user's unique reasoning patterns

**Voice & Authenticity:**
- Varied sentence lengths (short + medium + long)
- Natural transitions between ideas
- Human-like reasoning and contradictions
- Genuine argumentation, not generic AI output

**Research Integration:**
- Cite all major claims with [1], [2] format
- Integrate sources naturally into prose
- Acknowledge agreements and disagreements
- Build arguments from evidence

**IEEE Compliance:**
- Proper section structure maintained
- Correct citation format throughout
- Figures/tables properly captioned and referenced
- Page format and fonts correct

## Pause Points

During execution (Guided or Modular), user can:
- Request clarification
- Ask to revise a section
- Change direction mid-writing
- Return to planning if needed

Skill accommodates these changes and adjusts accordingly.

## Next Phase
Once execution completes (all sections written and approved), proceed to Phase 6: Verification.
