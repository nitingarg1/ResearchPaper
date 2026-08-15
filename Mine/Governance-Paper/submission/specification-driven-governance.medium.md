<!--
============================================================
MEDIUM POST — paste-ready
HOW TO USE THIS FILE:
- The METADATA block below is NOTES for you (title options, subtitle,
  tags, read time). Pick a title/subtitle and set them in Medium's editor.
- Paste everything under "===== ARTICLE (paste from here) =====" into
  Medium's editor. Markdown pastes cleanly.
- The "Image Prompts" section at the end is NOTES: feed each prompt to your
  image generator, then place the result at the matching [IMAGE n] marker.
- Apply the drop cap manually in Medium (select the first letter → drop cap).
============================================================
-->

# METADATA (notes — do not paste)

**Title options:**
1. Your AI Writes the Code. Who Reviews the Plan? (46 chars)
2. The Same Spec Doubled the AI — or Did Nothing (44 chars)
3. Stop Reviewing AI Code. Review the Spec Instead. (48 chars)

**Subtitle:** A spec that governed a separate step nearly doubled a weak model's pass rate — the exact same spec pasted into the prompt did nothing. Here's why the *delivery* mattered more than the spec.

**Suggested tags:** Artificial Intelligence, Software Engineering, Software Development, Large Language Models, Developer Productivity

**Estimated read time:** ~6 min

---

===== ARTICLE (paste from here) =====

# Your AI Writes the Code. Who Reviews the Plan?

### A spec that governed a separate step nearly doubled a weak model's pass rate — the exact same spec pasted into the prompt did nothing. Here's why the *delivery* mattered more than the spec.

[IMAGE 1 — hero]
Caption: When the machine writes the code, the review has to move upstream.
Alt: A blueprint glowing on a drafting table while faint lines of code assemble themselves above it.

<!-- drop-cap first letter -->
A junior engineer hands you a feature. It compiles. It passes every test they wrote. You ship it.

Two weeks later, a customer pays their insurance premium twice, because a "retry" quietly charged the card again. The code was never wrong about the happy path. It was wrong about the plan — and nobody reviewed the plan.

Now replace the junior engineer with an AI assistant that writes ten times as much code, ten times as fast. That is where a growing share of production software comes from today. And it is exactly the problem worth governing.

---

## The bottleneck moved, and we didn't

AI coding assistants made one thing abundant: code. In doing so, they quietly moved the hard part of software engineering from *writing* to *verifying*.

Writing is fast now. Verifying is still slow. So teams end up auditing mountains of AI-generated code after the fact — code that compiles, runs, and passes its own tests while hiding security holes, subtle bugs, and slow drift away from what anyone actually intended.

There's a name for it: the **governance gap** — AI raises the *volume* of code without raising our *confidence* in it. Reviewing the output doesn't scale. So the sharper question is this: what if you reviewed the *input* instead?

## The idea: review the spec, not just the code

Mature engineering teams already do something like this. Before they build, they run formal design reviews — a **high-level design** (the system's shape) and a **low-level design** (the nuts and bolts). Reviewers catch expensive mistakes while they're still cheap to fix, on paper, before a line of code exists.

The framework applies that same discipline to the one document that now steers the AI: the **specification** — the plain-language contract for what the software must do.

The logic is intuitive. A capable intern does great work when handed a precise brief and a playbook — and produces a mess when handed a vague one-liner. Large language models behave the same way. So the framework adds a **specification review gate**: humans review and approve the spec *before* generation, then treat the approved spec and designs as the single source of truth the code must answer to.

After the AI generates, a **drift check** compares the code against that approved baseline and flags any divergence — a missing field, an added behavior, a security control the spec required but the code skipped. Every flag routes to a human, who makes the final call: fix the code, or update the design. The machine generates at scale; the human spends judgment only where it's needed.

## The "aha": the same spec, two outcomes

Here's the result that reframes the whole conversation.

To test this, a weaker model got a genuinely hard task — an in-memory banking service with **twenty** interacting rules (overdraft protection, transfer atomicity, idempotency, audit completeness, and more), graded by a hidden test suite the model never saw.

They tried the *same specification* two ways. In the first, they pasted "here's a spec, now write the code" into a single prompt. In the second, they treated the spec as a separate, governing artifact: author the spec, then in a fresh step, implement strictly from it.

> **Pull quote:** The spec-in-the-prompt scored identically to giving no spec at all (23.8%). The spec that governed a separate step nearly doubled the pass rate, to 45.0%.

[IMAGE 2 — inline diagram]
Caption: Same words, different delivery — and only one moved the outcome.
Alt: A bar chart with three bars: direct and spec-in-prompt both low and equal, staged spec nearly double the height.

Same words. Two deliveries. Only one moved the needle. The lesson isn't "write specs" — it's that a specification has to *govern* the work, not just decorate the prompt.

## The honest twist that makes it trustworthy

Most treatments would stop at the good news. But there's a control worth running that undercuts the easy story.

When "specify first" prompting appears to work wonders on simple tasks, ask: is that the *spec* helping, or just the extra *thinking* the spec forces? So add a third option that asks the model to reason about edge cases first but write no spec at all.

That reasoning step captured almost all of the gain. On one model the scores went from 59% (just write code) to 95% (reason first) to 92% (spec first) — the spec added essentially nothing beyond the deliberation.

> **Pull quote:** The dramatic gains people attribute to "specifying first" are, on simple tasks, largely a reasoning effect in disguise.

There's a matching effort finding: on a sprawling payroll feature with twenty-six edge cases, the spec-driven approach reached the *same* result as messy iterative prompting in about **two turns instead of five** — roughly half the wall-clock time. But it's worth not overselling it: on those weak free-tier models, *both* approaches were unreliable. The spec was faster to the same mediocre finish line, not a fix for a flaky model.

## When it actually pays off

Put the studies together and a clean rule emerges — not "always write specs," but a targeting rule.

Specification discipline pays the most in one specific corner: **hard, multi-constraint work** built by a **capable-but-imperfect model**. On that complex banking task, the weaker model (with room to improve) gained +21 points; the strong model — which already aced the task — gained just +2. And on trivial tasks, the apparent win was mostly that reasoning effect.

- **Skip the ceremony** for throwaway scripts and prototypes.
- **Skip it too** when your assistant reliably one-shots the whole task.
- **Reach for it** for regulated, high-stakes, long-lived systems — finance, healthcare, insurance — where many constraints must stay consistent and intent must survive over time.

## The caveats, stated plainly

This is preliminary, directional evidence, and it's worth saying so loudly. Sample sizes are small. Two of the three studies rest on a single task each, so they're case-level evidence, not general estimates. Most effects are trends, not statistically significant results.

There's even a confound in the headline win: the winning approach runs the model twice, so part of its edge might come from the second pass rather than the spec itself — a control that's necessary follow-up work. Honest evidence hands you the knife you'd use against it.

---

The junior engineer's code compiled and passed its tests, and still charged the customer twice — because the plan was never reviewed.

The fix wasn't to read every line the machine wrote. It was to move the review upstream, to the plan, and hold the code accountable to it. Make the code abundant. Just don't make the plan optional.

*If this shifted how you think about shipping AI-written code, give it a clap and follow — I write about building dependable software in the age of AI assistants.*

===== ARTICLE (paste to here) =====

---

## Image Prompts (notes — generate these, then drop them at the markers above)

**Consistent visual style for all images:** clean modern 3D render with soft studio lighting, deep indigo-and-slate palette with a single warm amber accent, calm and precise engineering mood.

[IMAGE 1 — hero]
Caption: When the machine writes the code, the review has to move upstream.
Alt: A blueprint glowing on a drafting table while faint lines of code assemble themselves above it.
```
A glowing architectural blueprint resting on a dark drafting table, faint
translucent lines of code assembling themselves into a structure in the air
above it, the blueprint clearly the source the code flows from, wide cinematic
composition with the eye led from blueprint up to code, clean modern 3D render
with soft studio lighting, deep indigo-and-slate palette with a single warm
amber accent on the blueprint, calm and precise engineering mood, 16:9,
no text in image
```

[IMAGE 2 — inline diagram]
Caption: Same words, different delivery — and only one moved the outcome.
Alt: A bar chart with three bars: direct and spec-in-prompt both low and equal, staged spec nearly double the height.
```
A clean minimalist 3D bar chart with three vertical bars on a simple baseline,
the first two bars short and exactly equal in height, the third bar nearly
double the height and highlighted, generous negative space, centered balanced
composition, clean modern 3D render with soft studio lighting, deep
indigo-and-slate bars with the tall bar glowing in warm amber, calm and precise
engineering mood, 3:2, no text in image
```

[IMAGE 3 — inline concept metaphor] (optional third image — place near "When it actually pays off")
Caption: The payoff lives in one corner: hard problems, capable-but-imperfect models.
Alt: A two-by-two grid of tiles where a single corner tile glows brightly while the others stay dim.
```
A two-by-two grid of floating translucent tiles arranged like a matrix, three
tiles dim and inert, the single top-right corner tile glowing brightly from
within as the clear focal point, clean isometric composition emphasizing the one
lit corner, clean modern 3D render with soft studio lighting, deep
indigo-and-slate tiles with warm amber light in the active tile, calm and precise
engineering mood, 16:9, no text in image
```
