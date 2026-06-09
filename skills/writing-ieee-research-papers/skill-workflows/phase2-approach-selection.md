# Phase 2: Workflow Approach Selection

## Overview
Duration: 2-3 minutes
User Actions: Choose 1 of 3 workflow approaches
Skill Output: Confirmed workflow approach, user expectations set

## Process Flow

After understanding the user's topic, the skill presents 3 contextual approaches 
and asks which best matches their needs.

## Three Approaches Presented

### Approach 1: "Guided Conversation"

**Best For:**
- Novel or cutting-edge research topics
- High publication ambitions
- Maximum authenticity priority
- Users who want iterative feedback

**How It Works:**
- Skill writes 1-2 sections at a time
- User reviews and provides feedback
- Skill iterates based on feedback
- Process continues through all sections

**Characteristics:**
- Slowest execution (1-4 hours depending on paper length)
- Highest user involvement (feedback at each section)
- Highest authenticity (continuous refinement captures your voice)
- Lowest AI detection risk (iterative improvements ensure human-like quality)

**Timeline:** 3-4 hours for complete paper (includes feedback loops)

**Best When:** You want publication-quality output and have time to engage

### Approach 2: "Batch Processing"

**Best For:**
- Well-researched topics you understand deeply
- Tight deadlines
- Fast turnaround priority
- Minimal interruptions preferred

**How It Works:**
- Skill generates complete paper end-to-end
- All sections written based on plan
- Single output: finished paper
- No mid-writing feedback loops

**Characteristics:**
- Fastest execution (1-2 hours)
- Minimal user involvement (one-time configs, then delivery)
- High authenticity (style analysis applied systematically)
- Medium AI detection risk (faster generation may have less variation)

**Timeline:** 1-2 hours for complete paper

**Best When:** You have a deadline or understand the topic deeply

### Approach 3: "Modular Workflow"

**Best For:**
- Iterative refinement preference
- Component reuse across papers
- Users who want control over sequence
- Varied paper types

**How It Works:**
- Skill executes individual modules as user requests
- Modules: Research, Outline, Section Writing, Formatting
- User decides sequence and timing
- Can use modules independently

**Characteristics:**
- Variable execution time (per-module basis)
- Medium user involvement (request modules as needed)
- High authenticity (modular approach maintains voice consistency)
- Low AI detection risk (varied module execution)

**Timeline:** 2-3 hours for complete paper (modular)

**Best When:** You want flexibility and potentially reuse components

## Skill Logic for Recommendations

Based on topic urgency and complexity:

| Urgency | Complexity | Recommended | Fallback |
|---------|-----------|-------------|----------|
| Low | Novel | Guided | Batch |
| Low | Established | Guided | Batch |
| Medium | Novel | Guided | Modular |
| Medium | Established | Batch | Modular |
| High | Novel | Modular | Batch |
| High | Established | Batch | Guided |

## Presentation Script

**Prompt:**
```
Based on your topic and timeline, here are 3 approaches to writing your paper:

APPROACH 1: "Guided Conversation" (Recommended for your topic)
- I write sections iteratively, you provide feedback at each stage
- Slowest but highest quality and most authentic
- Best for: Novel topics, high publication standards
- Time: 3-4 hours (with your feedback cycles)
- AI Detection: Lowest risk (continuous refinement)

APPROACH 2: "Batch Processing" 
- I generate your complete paper end-to-end in one workflow
- Fast and efficient, minimal interruptions
- Best for: Tight deadlines, well-researched topics
- Time: 1-2 hours
- AI Detection: Medium risk

APPROACH 3: "Modular Workflow"
- Use individual modules (Research, Outline, Write, Format) as needed
- Maximum flexibility, reusable components
- Best for: Iterative development, multiple papers
- Time: 2-3 hours (your choice of sequencing)
- AI Detection: Lowest risk (varied execution)

Which approach resonates with you? (Type: 1, 2, or 3)
```

## After User Selects

- [ ] Confirm choice
- [ ] Explain next steps
- [ ] Set expectations for involvement level
- [ ] Proceed to Phase 3: Configuration

## Next Phase
Once approach is selected, proceed to Phase 3: Configuration.
