# Self-Score — duplicate-payments-safe-retries.md

Rubric: `tradeArticleWriter/checklists/trade-article-rubric.md` (0–5 per dimension).

| # | Dimension | Score | Justification |
|---|---|---|---|
| 1 | Angle tightness | 5 | One pain point — duplicate payments from timeout-after-submission; thesis states it in a single sentence. No survey of the full framework. |
| 2 | Technical accuracy | 5 | Every tool, identifier, formula, and number traces to the paper; automated checksum diff shows 0 drift. (Hard gate ≥4 met.) |
| 3 | Practical value | 4.5 | Reader can act today: 4 idempotency layers, the 7-identifier model, a retry/non-retry table, and a "riskiest disbursements first" rollout. No copy-paste code (paper has none), so not a 5. |
| 4 | Original insight | 4.5 | Defensible contrarian thesis ("submitted ≠ settled"; "throttling trades duplicates for delays") + the named payment-identity model and the duplicate-risk expression. |
| 5 | Voice match | 4.5 | Owner fingerprint present — `...` 5.09/1000, "Couple of", "May be", short varied sentences, plain bullets, "Closing this out", 0 semicolons/em-dash sandwiches. Slightly above target avg sentence length, hence not 5. |
| 6 | Hook & flow | 5 | Hard hook on the timeout moment + the 5,000-exceptions number; scannable subheads; strong CTA close with a sticky last line. |
| 7 | Evidence & proof | 4 | Real analytical model (E[dup]_naive vs E[dup]_idem, N·f·d → ~1,000/5,000) with honest threats-to-validity. Not a 5 because it is analytical/illustrative, not a production case study (the source has no empirical data). |
| 8 | AI-tell hygiene | 5 | Base R01–R20 + trade T01–T08 all clean; verified 0 banished words, 0 semicolons, 0 rhetorical questions, 0 influencer openers. |
| 9 | Reader fit & readability | 4.5 | Nailed to one reader (insurance payments engineers); reading grade ~10–11, appropriate. Table + formulas pitched at the right depth. |
| 10 | Integrity | 5 | Zero fabricated facts; conceptual/illustrative framing preserved; conflicts = none; 0 orphan `[NEEDS:]`; unsupplied personal details left out rather than invented. (Hard gate = 5 met.) |

**Average: 4.65 / 5** (well above the 3.5 warn threshold)

## Hard gates
- [x] Dimension 2 (accuracy) ≥ 4 — scored 5
- [x] Dimension 10 (integrity) = 5
- [x] No fabricated statistic, client, quote, or version
- [x] At least one data visual — retryable vs non-retryable table present
- [x] Headline is one of 3 owner-approved options (listed at top of article)

## 10-step pre-submission workflow (final yes/no)
- [x] Single, tight angle stated in the thesis sentence
- [x] Every statistic/version/incident traces to an interview answer (the paper)
- [x] At least one data visual present
- [x] Active voice throughout the Solution section
- [x] Conflicts disclosed where relevant (none required)
- [x] No fabricated client names, quotes, or metrics (no orphan `[NEEDS:]`)
- [x] Headline is one of 3 options
- [x] Voice + anti-AI scrub passes

## Verdict
**Publish-ready** for an InfoQ-style engineering audience. One pre-publish choice left to the
owner: pick the headline (default = option 1) and confirm the byline should appear with no
role/affiliation line. If you want a personal war story or a named production result added,
that requires real input from you — I will not invent it.
