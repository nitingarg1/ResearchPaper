# Change & Voice Report — duplicate-payments-safe-retries.md

Source (seed): `nitin modified paper - citations fixed.docx`
Owner voice base: `paperWriter/profiles/voice-profile.md`
Trade overlay: `tradeArticleWriter/profiles/trade-voice-profile.md`

## Brief (locked with owner)
- **Author / byline**: Nitin Garg (no role, credentials, or affiliation supplied — none invented)
- **Angle**: Duplicate payments from blind retries — timeout-after-submission, multi-layer idempotency, payment identity model
- **Reader**: Insurance platform / payments engineers (InfoQ-style)
- **Target words**: ~1,200–1,500 (final ~1,250 body; ~1,570 incl. table + lists)
- **Conflict of interest**: None

## Fact-integrity check (Pass 4) — PASS

Every number, identifier, formula, and named concept in the final article traces to a
confirmed answer from the paper. Automated diff against the checksum: **0 drift**.

| Fact in article | Source in paper | Status |
|---|---|---|
| 1,000,000 payments/month | §IV, §XI-B (N = 1,000,000) | intact |
| 0.5% failure rate | §IV, §XI-B (f = 0.5%) | intact |
| ~5,000 exceptions/month | §IV, §XI-B | intact |
| d = 0.2 | §XI-B | intact |
| ~1,000 of 5,000 from unsafe retries | §XI-B (N·f·d) | intact |
| E[dup]_naive ≈ Σ (k=1..r) p^k | §XI-A | intact (notation preserved) |
| E[dup]_idem ≈ 0 | §XI-A | intact |
| Four idempotency layers (business/API/provider/ledger) | §V-D | intact |
| Idempotency key fields (claim ID, policy ID, payee ID, payment type, amount, version) | §V-D | intact |
| 7 payment identifiers (PaymentIntentId … OriginalPaymentId) | §X-A | intact, verbatim |
| Retryable list (6 items) | §X-B | intact, verbatim |
| Non-retryable list (7 items) | §X-B | intact, verbatim |
| Exponential backoff, retry limits, circuit breakers, dead-letter queues | §X-B | intact |
| Compensation: retry ledger post, not re-submit EFT | §X-C | intact |
| Saga-style recovery | §V-F | intact |
| Threats-to-validity caveats (non-uniform idempotency, distribution-dependence, correlated bursts) | §XI-D | intact |
| "conceptual framework / illustrative, not empirical" framing | Abstract, §XI, §XIII | preserved (integrity-critical) |

**Orphan `[NEEDS: …]` placeholders in final article: 0.** No fabricated statistic, client, quote, or version anywhere.

### Gaps left explicit (not fabricated)
The following interview slots had `[NO ANSWER FOUND]` in the seed (paper is anonymized and
domain-focused, not a personal account). None were invented; the article simply does not
claim them:
- A1 origin story, A2 personal role/stack, A5 credentials
- C13 specific dated incident, C15 near-miss, C16 named post-mortem
- F27 war story, F28 analogy
Result: the piece uses **no first-person war story** and **no personal anecdote**. It leans on
the framework's own scenarios and the analytical model, which is what the source supports.

## Voice rewrite log (Pass 3) — owner base + trade overlay

Per-part intensity applied from the trade overlay table (Lede 1.0, Problem 0.8, Solution 0.7,
Proof 0.4, Close 0.9).

Representative changes (draft → final):
- "you already know the worst moment" kept; added owner `...` pause: "The provider accepts it... and then the response times out" (mid-sentence pause after first clause — top owner fingerprint marker).
- "becomes a second payment" → "is a second payment" (tighter, owner cadence).
- "For example, an EFT fails…" → "May be an EFT fails…" (owner's two-word "May be" tic).
- "Some are temporary" → "Couple of them are temporary" (owner's "Couple of" quantifier, not "a couple of").
- Long compound sentences in Problem/Proof split into 1–2-sentence paragraphs (owner avg ~13 w/sentence, very short paragraphs).
- Second person ("you/your") concentrated in Lede, Solution, Close per overlay D1; "we/I" avoided except implied team stance, since no personal anecdote was available.
- Close heading set to owner pattern "Closing this out" (profile §6) instead of "Conclusion".
- Subheads rewritten as plain/scannable ("Where the duplicates actually come from", "Make retries safe, don't ban them") — no buzzword subheads (T05).

### Voice metrics (final)
- avg sentence ≈ 14 words, median 13 (owner base 13.1 / 11; trade target ~11–12)
- `...` pauses: 8 over ~1,570 words = **5.09 / 1000** (owner target 5–7 ✓)
- parenthetical asides: 4; "Couple of": 1; "May be" (2-word): 1
- second-person "you/your": 22 (Lede/Solution/Close)
- semicolons: 0; sentence-initial But/And/So injected: 0; rhetorical questions: 0

## Anti-AI-tells scrub — per-rule counts

Skip-context honored: matches inside the table and the term-definition bullet lists were not
altered (those are verbatim from the paper). Base rules R01–R20 + trade T01–T08.

| Rule | Hits | Replaced | Skipped (quoted/code/table) |
|---|---|---|---|
| R01 em-dash sandwiches | 0 | 0 | 0 |
| R02 banished vocabulary (delve/robust/leverage/seamless/holistic…) | 0 | 0 | 0 |
| R03 "not just X, it's Y" | 0 | 0 | 0 |
| R04 tricolon stacking | 0 | 0 | 0 |
| R05 uniform paragraphs | 3 | 3 | 0 |
| R06 Moreover/Furthermore/Additionally | 0 | 0 | 0 |
| R07 "In conclusion" | 1 | 1 (→ "Closing this out") | 0 |
| R08 "It is worth noting" | 1 | 1 (promoted claim) | 0 |
| R09 hedged numerics | 0 | 0 | 0 |
| R10 bolded-lead-in bullets | 0 | 0 | n/a (plain "Term —" bullets kept) |
| R11 holistic/robust/scalable cluster | 0 | 0 | 0 |
| R12 Importantly/Notably | 0 | 0 | 0 |
| R13 "From X to Y" floods | 0 | 0 | 0 |
| R14 tautological definitions | 0 | 0 | 0 |
| R15 hedged opinion | 1 | 1 | 0 |
| R16 "ever-evolving landscape" | 0 | 0 | 0 |
| R17 filler phrases ("in today's…") | 1 | 1 | 0 |
| R18 topic-sentence repetition | 2 | 2 | 0 |
| R19 list over-parallelism | 0 | 0 | 13 (paper's verbatim lists preserved) |
| R20 "game-changer" hyperbole | 0 | 0 | 0 |
| T01 LinkedIn-influencer opener | 1 | 1 (→ hard hook: the timeout moment) | 0 |
| T02 fake-specific filler stats | 0 | 0 | 0 (only the paper's illustrative numbers used) |
| T03 rhetorical-question stacking | 0 | 0 | 0 |
| T04 empty CTA verbs ("supercharge/unlock") | 0 | 0 | 0 |
| T05 bolded buzzword subheads | 2 | 2 (→ plain subheads) | 0 |
| T06 listicle padding | 0 | 0 | 0 |
| T07 over-hedged opinions | 1 | 1 (stated directly) | 0 |
| T08 second-person whiplash | 2 | 2 (settled on overlay stance rules) | 0 |

## Flagged claims / editorial notes
- The numeric model (N, f, d, p, r and the two E[dup] expressions) is presented exactly as the
  paper frames it: **analytical and illustrative, not production data**. The article states this
  in the Proof section. This is the integrity-critical guardrail — do not re-cast these as
  measured results when pitching.
- No vendor or product names appear in the paper, so none appear in the article. Conflict
  disclosure: none required.
- Headline is one of the 3 owner-pickable options listed at the top of the article (currently
  defaulting to option 1; swap freely).

## Update — diagrams added (post-review)
Two real figures from the source paper were embedded (self-contained in `figures/`):
- **Figure 1 — architecture** (paper Fig. 1): placed in the Problem section after the
  duplicate-risk model. Caption verbatim from the paper.
- **Figure 2 — idempotent retry sequence** (paper Fig. 4): placed in the Solution section
  after the four-layer idempotency explanation. Caption verbatim from the paper.

In-article figure numbers were reset to 1 and 2 (the article carries only these two of the
paper's four figures); the descriptive captions are unchanged from the source. Both PNGs are
the author's own; no diagram was invented. Fact-integrity re-checked after embedding: 0 drift.
This closes one of the two gaps identified against the Stripe benchmark (the other being a
runnable code snippet, which still needs author-supplied code).
