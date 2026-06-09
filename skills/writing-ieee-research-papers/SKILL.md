---
name: writing-ieee-research-papers
description: Use when writing IEEE-standard research papers end-to-end—from topic conception through publication-ready output. Provides three workflow options (guided, batch, modular), preserves your authentic writing voice to avoid AI detection, and includes mandatory verification (AI detection < 15%, fact-checked claims).
---

# Writing IEEE Research Papers

## Overview

This skill guides you through creating publication-quality IEEE-standard research papers while preserving your authentic voice and avoiding AI detection flags. The workflow includes:

1. **Topic-first approach** - Discuss your research idea, then choose your workflow
2. **Three flexible modes** - Guided conversation, batch processing, or modular workflow
3. **Style preservation** - Analyzes your existing papers to maintain your natural voice
4. **AI-detection conscious** - Uses varied structures, human-like reasoning, your vocabulary
5. **Mandatory verification** - Ensures AI detection < 15%, all claims fact-checked with proper citations
6. **Publication-ready output** - IEEE-compliant formatting, citations, ready to submit

## When to Use

**Use this skill when:**
- You're starting a new research paper from scratch
- You want to avoid AI detection (maintain your authentic voice)
- You need IEEE-standard formatting and compliance
- You want flexible workflow options (guided iteration vs. batch generation vs. modular)
- You want publication-ready output with verification

**Don't use this skill when:**
- You already have a completed paper needing minor edits (use editing skills instead)
- You're not concerned about AI detection
- You need non-IEEE formatting

## Quick Reference

**Workflow Phases:**
1. **Gather** - Tell the skill your research topic and domain
2. **Choose** - Pick your workflow based on your topic
3. **Configure** - Set up style analysis, sources, paper type
4. **Plan** - Create outline, collect sources, get approval
5. **Execute** - Write the paper (guided, batch, or modular)
6. **Verify** - AI detection check, fact-check all claims, verify citations

**Key Decision Points:**
- Phase 2: Choose Guided Conversation, Batch Processing, or Modular Workflow
- Phase 3: Choose auto-discovery or manual source provision
- Phase 4: Approve plan before writing begins (HARD GATE)
- Phase 5: Confirm "execute" before paper generation starts (HARD GATE)
- Phase 6: Verification must pass (AI < 15%, all claims verified) (MANDATORY)

## Core Principles

1. **Your voice matters** - The skill learns from your writing to preserve authenticity
2. **Verification is mandatory** - No paper is marked done until AI detection and fact-checking pass
3. **Flexibility first** - Three workflow options adapted to your topic and time
4. **Publication-ready always** - Output meets IEEE standards from the start
5. **Factually accurate** - Every claim backed by cited research
6. **Hard gates protect quality** - Plan approval and verification are non-negotiable checkpoints

## Workflow Phase Overview

The skill operates through 6 sequential phases:

**Phase 1: Topic & Context Gathering** (5-10 min)
- Discuss your research topic, domain, and motivation
- Skill captures your research direction

**Phase 2: Approach Selection** (2-3 min)
- Choose between Guided Conversation, Batch Processing, or Modular Workflow
- Selection based on your topic and constraints

**Phase 3: Configuration** (10-15 min)
- Analyze your writing style from sample papers
- Choose source discovery method (auto or manual)
- Select paper type (conference or journal)

**Phase 4: Planning** (30-45 min)
- Refine research question
- Generate detailed outline
- Collect 15-20 research sources
- Create detailed plan → USER APPROVAL REQUIRED

**Phase 5: Execution** (1-4 hours depending on approach)
- Write paper using chosen approach
- Guided: section-by-section with feedback
- Batch: complete end-to-end generation
- Modular: module-by-module as requested

**Phase 6: Verification** (30-60 min) - MANDATORY
- Check AI detection (must be < 15%)
- Fact-check all claims (verify sources)
- Audit all citations (IEEE format)
- Generate verification report
- Paper must pass ALL checks before completion

For detailed workflow information, see: `skills/writing-ieee-research-papers/skill-workflows/`

## Common Questions

**Q: How does the skill avoid AI detection?**
A: It analyzes your existing papers to extract your natural writing patterns (vocabulary, sentence structures, argumentation style) and applies those patterns throughout the new paper. It uses varied sentence structures, human-like transitions, natural contradictions, and your authentic voice to stay below the 15% detection threshold.

**Q: Can I use this with sources I provide instead of auto-discovering?**
A: Yes. Phase 3 lets you choose either auto-discovery via Google Scholar/arXiv or provide your own sources. The skill will work with either approach.

**Q: What happens if AI detection is too high?**
A: The verification phase (Phase 6) will flag it. You'll rewrite problem sections to increase authenticity, then re-check. The paper isn't marked complete until AI detection is confirmed < 15%.

**Q: How do I know all my claims are verified?**
A: Phase 6 includes complete fact-checking. Every factual statement is checked against sources. If a claim lacks citation or is inaccurate, the skill flags it and you fix it before approval.

**Q: Which workflow should I choose?**
A: The skill presents 3 options after you provide your topic:
- **Guided**: Best for novel topics or high publication standards (you get feedback at each section)
- **Batch**: Best for well-researched topics or tight deadlines (full paper generated end-to-end)
- **Modular**: Best for iterative refinement or reusing components across papers

**Q: How long does this typically take?**
A: Guided approach: 3-4 hours (with feedback loops). Batch: 1-2 hours. Modular: 2-3 hours (variable). Plus 30-60 minutes for verification phase.

## Implementation Notes

For skill implementers: This skill requires integration with:
- Document analysis tools (to extract style profiles from sample papers)
- Paper discovery APIs (Google Scholar, arXiv)
- AI detection services (Originality.ai, Turnitin, GPTZero, Content at Scale)
- Fact-checking and citation verification system
- IEEE template and formatting compliance checking

See implementation plan: `docs/superpowers/plans/2025-06-08-ieee-research-paper-skill-implementation.md`

---

**Use this skill by invoking it with your research topic. The skill will guide you through each phase to create a publication-ready IEEE research paper.**
