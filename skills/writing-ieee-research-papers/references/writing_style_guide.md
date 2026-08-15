# Academic Writing Style Guide

Conventions applied during Phase 5 and checked by `scripts/verify_paper.py`.

## Tone & voice
- Formal, objective, precise; present tense for facts, past for specific studies
- Quantify claims with metrics — avoid "very, many, significant" without data
- Define acronyms on first use: "Context-Aware Systems (C-AS)"

## Draft order (write in this sequence)
1. Methodology (core contribution) 2. Introduction 3. Related Work 4. Results 5. Discussion/Conclusion 6. **Abstract last** (summary of finished paper)

## Section guidance
- **Abstract:** context → gap → approach → results; self-contained, 100–250 words
- **Introduction:** real-world hook → general-to-specific → contribution list → roadmap
- **Related Work:** group by theme; "Unlike [X], our approach…"; name the gap
- **Results:** tables/figures, compare to baselines quantitatively, report negatives

## Authentic voice (no fabricated metrics)
- Match YOUR corpus stats: run `extract_corpus.py --mode parse` on your samples; target the measured avg sentence length, not a guess.
- Vary sentence length (verifier reports variance); minimize AI-tells (delve, leverage, tapestry, robust, seamless). The goal is your natural voice, not defeating a detector.

## Honesty
User provides the technical content/findings; the skill structures, writes, and verifies. Acknowledge limitations explicitly.
