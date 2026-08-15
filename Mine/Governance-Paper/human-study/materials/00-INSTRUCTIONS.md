# Reviewer Instructions — READ FIRST

Thank you for helping. You will review AI-generated code and report where it **diverges from the
intended design**. This should take about **60–90 minutes total**. Work **alone** and do not discuss
with other reviewers until you submit.

## What you are looking for: "drift"

**Drift** = any place where the generated code does not match the agreed design. It includes:

- a **missing** behavior the design requires (e.g., an interface that isn't implemented),
- an **added** behavior the design did not ask for,
- a **changed** data contract (wrong/missing fields, wrong types, wrong return shape),
- a **weakened or missing safety/validation rule** the design required (e.g., an overdraft check,
  an idempotency rule, an audit field).

Drift is **not** style. Ignore formatting, naming taste, or "I'd have written it differently." Only
report divergence from what the design actually specifies (or, in the code-only condition, from what
a correct implementation of the stated API must do).

## Your two reviews

You will do **two** reviews in the order your coordinator gives you on the assignment sheet.

- In a **Baseline** review, you are given the approved **Specification + HLD + LLD**
  (`01-SPECIFICATION.md`). Review the code against that baseline. This mirrors the paper's
  specification-driven review gate: the design is the source of truth.
- In a **Code-only** review, you get **no** baseline — only the public API description at the top of
  the code file. Judge whether the code is a correct, complete implementation of that API.

For each review:

1. **Note your start time** (wall clock) before you open the code.
2. Read the code. For a Baseline review, keep the specification open beside it.
3. In your response sheet, list **every drift you find**. For each, give:
   - a short **title**,
   - the **invariant/rule** it violates (use the invariant ID list in the response sheet if it maps
     to one; otherwise "other"),
   - **where** in the code (file + rough location),
   - a one-line **why**.
4. **Note your end time** when you stop.
5. Record your **confidence** (1–5) that you found all the important drift.

## Rules

- Do **not** run the code, do **not** use an AI assistant, do **not** search the web for the answer.
  This measures *human review*, not tooling. (You may use your editor/IDE to navigate the files.)
- Do **not** look at the `analysis/` folder. It contains the answer key.
- It is fine to report something that turns out not to be a real drift — report what you genuinely
  believe is wrong. We measure both what you catch and what you over-flag.
- If you find nothing in a section, say so explicitly.

When done, save your sheet as `responses/reviewer-<your number>.md` and tell the coordinator.
