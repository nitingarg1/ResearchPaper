---
name: writing-ieee-research-papers
description: Use when writing IEEE or ACM research papers end-to-end—from topic conception through publication-ready output. Three workflows (guided, batch, modular), preserves your authentic writing voice via measured style profiles, and includes real local verification (Flesch, sentence variance, AI-tell + citation counts via scripts/verify_paper.py) plus IEEE two-column .docx export.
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
- Phase 6: Verification must pass (measured metrics: abstract, citations, style-match) (MANDATORY)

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
- Run `scripts/verify_paper.py` for measured metrics (Flesch, citations, style-match)
- Fact-check all claims (verify sources)
- Audit all citations (IEEE format)
- Optional AI-detection APIs if keys configured
- Paper must pass local gates before completion

For detailed workflow information, see: `skills/writing-ieee-research-papers/skill-workflows/`

## Common Questions

**Q: How does the skill preserve my authentic voice?**
A: It MEASURES your existing papers with `scripts/extract_corpus.py` (avg sentence length, headings, vocabulary) and matches those numbers, not a guess. `scripts/verify_paper.py` then reports your draft's real Flesch score, sentence-length variance, AI-tell frequencies, and a style-match % vs. your corpus — so quality is measured, not asserted. Detection-tool APIs are optional, not the goal.

**Q: Can I use this with sources I provide instead of auto-discovering?**
A: Yes. Phase 3 lets you choose either auto-discovery via Google Scholar/arXiv or provide your own sources. The skill will work with either approach.

**Q: What happens if quality metrics fall short?**
A: Phase 6 runs `scripts/verify_paper.py` and reports measured values. If the abstract is too short, citations < 10, or style-match < 70%, the gate flags it (non-zero exit). You revise and re-run. Optional detection APIs run only if you add keys.

**Q: How do I know all my claims are verified?**
A: Phase 6 includes complete fact-checking. Every factual statement is checked against sources. If a claim lacks citation or is inaccurate, the skill flags it and you fix it before approval.

**Q: Which workflow should I choose?**
A: The skill presents 3 options after you provide your topic:
- **Guided**: Best for novel topics or high publication standards (you get feedback at each section)
- **Batch**: Best for well-researched topics or tight deadlines (full paper generated end-to-end)
- **Modular**: Best for iterative refinement or reusing components across papers

**Q: How long does this typically take?**
A: Guided approach: 3-4 hours (with feedback loops). Batch: 1-2 hours. Modular: 2-3 hours (variable). Plus 30-60 minutes for verification phase.

## Tooling (scripts/)

Bundled, dependency-light Python (verified by `python scripts/smoke_test.py`):
- `extract_corpus.py` — parse/anonymize your samples → measured style profile (Phase 3)
- `verify_paper.py` — real Flesch, sentence variance, AI-tells, citation/abstract counts, style-match (Phase 6)
- `to_ieee_docx.py` — finished paper → IEEE two-column .docx (Phase 5/6)
- `smoke_test.py` — sanity checks; run anytime

Specs in `references/` (`ieee_formatting_specs.md`, `acm_formatting_specs.md`, `writing_style_guide.md`). Detection-tool APIs are optional and config-gated; the default verification is local. The user provides research content — the skill structures, writes, and measures.

---

**Use this skill by invoking it with your research topic. The skill will guide you through each phase to create a publication-ready IEEE research paper.**
