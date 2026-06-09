# Phase 3: Configuration

## Overview
Duration: 10-15 minutes
User Actions: Provide configuration preferences
Skill Output: Style profile, source strategy, paper type, verification readiness

## Sub-Steps

### 3.1: Style Analysis

**Objective:** Extract user's writing style from sample papers

**Process:**
1. Access sample papers from: `/Users/nitingarg/Personal/ResearchPapers/Sample/`
2. Parse each document (PDF, Word, etc.)
3. Extract text and analyze:
   - Vocabulary frequency and complexity (80/20 words)
   - Average sentence length
   - Sentence structure variety (simple/compound/complex ratio)
   - Paragraph length patterns
   - Transition word preferences
   - Evidence and example usage patterns
   - Active vs. passive voice ratio
   - Technical depth vs. accessibility balance
   - Citation style and frequency
   - Argumentation patterns (inductive/deductive)

4. Create internal "Style Profile" document

**Output to User:**
```
STYLE PROFILE ANALYSIS
======================

Based on your sample papers, I've identified these writing characteristics:

Vocabulary:
- Average word complexity: Medium-High
- Preferred technical terms: [list top 20]
- Unique phrases/patterns: [examples]

Sentence Structure:
- Average length: 18-22 words
- Structure variety: 40% simple, 35% compound, 25% complex
- Favorite transitions: "Furthermore", "However", "In addition"

Argumentation:
- Primary style: Evidence-based with logical progression
- Evidence usage: 2-3 supporting examples per major claim
- Tone: Professional, slightly formal, occasionally conversational

Authenticity Markers:
- Personal touches: [specific patterns that make it "yours"]
- Unique characteristics: [distinctive writing habits]

I'll apply this throughout your paper to maintain your authentic voice.
```

**User Confirmation:**
"Does this sound like your writing? Any adjustments before I proceed?"

---

### 3.2: Source Collection Method

**Objective:** Determine how to gather research sources

**Presentation:**
```
How would you like to provide research sources for your paper?

OPTION A: Auto-Discovery (Recommended)
- I search Google Scholar, arXiv, conference proceedings
- For your topic keywords, I'll find 25-30 candidate papers
- You select the 15-20 most relevant
- Advantage: Comprehensive, saves time on finding papers
- Disadvantage: May include some less relevant papers

OPTION B: Manual Provision
- You provide papers (PDFs, links, titles)
- I'll organize and summarize them
- Requires minimum 10-15 sources for comprehensive coverage
- Advantage: You control sources, ensure accuracy
- Disadvantage: More manual work on your part

Which would you prefer? (Type: A or B)
```

**If Option A:**
- Specify search terms (use topic + domain)
- Which sources to prioritize? (All sources / Conference proceedings / Journal articles / arXiv preprints)
- Date range for papers? (Last 5 years / Last 10 years / Any date)

**If Option B:**
- Ask user to provide:
  - List of paper titles/PDFs
  - Links to papers
  - Any specific sources they want included
- Confirm minimum 10-15 sources

**Output:**
```
SOURCE DISCOVERY METHOD: [A or B]
Focus Areas: [specified]
Priority Sources: [specified]
Expected Paper Count: 15-25
Timeline: [search will take 10-15 minutes]
```

---

### 3.3: Paper Type Selection

**Objective:** Determine output format (conference vs. journal)

**Presentation:**
```
What type of IEEE paper are you targeting?

CONFERENCE PAPER
- Length: 8-12 pages
- Depth: Concise argumentation
- Focus: Novel contribution, timely insights
- Sections: Abstract, Intro, Related Work, Methodology, 
           Results, Discussion, Conclusion, References
- Best for: Sharing latest work, conference presentations
- Venues: IEEE conferences, symposiums

JOURNAL PAPER
- Length: 15-20+ pages
- Depth: Comprehensive analysis, detailed evaluation
- Focus: Thorough exploration, mature contribution
- Sections: Abstract, Intro, Related Work, Methodology,
           Results, Discussion, Implications, Conclusion, References
- Best for: Deep dives, permanent reference, specialized journals
- Venues: IEEE journals, peer-reviewed publications

Which would you prefer? (Type: Conference or Journal)

If you're targeting a specific venue, enter its name (optional):
[e.g., "IEEE Transactions on Cloud Computing" or "ICML 2025"]
```

**User Selection:**
- Conference or Journal
- Specific venue if known

**Output:**
```
PAPER TYPE: [Conference/Journal]
PAGE RANGE: [8-12 / 15-20+]
SECTIONS: [standard template]
TARGET VENUE: [if provided]
IEEE COMPLIANCE: Verified
```

---

### 3.4: Configuration Summary

**Skill displays:**
```
═════════════════════════════════════════
CONFIGURATION SUMMARY
═════════════════════════════════════════

✓ Style Profile: Extracted and ready
✓ Source Method: [Option A/B with details]
✓ Paper Type: [Conference/Journal]
✓ Target Venue: [if provided]
✓ IEEE Compliance: Verified

Next Steps:
1. I'll search for/organize sources (10-15 minutes)
2. Create detailed outline (Phase 4)
3. Get your approval on plan
4. Execute paper writing (Phase 5)
5. Verify AI detection & fact-check (Phase 6)

Ready to proceed? (Type: Yes / Let me adjust)
```

## Next Phase
Once configuration is confirmed, proceed to Phase 4: Planning.
