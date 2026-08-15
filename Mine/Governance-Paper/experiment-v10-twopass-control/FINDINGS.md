# experiment-v10 — two-pass control (FINDINGS)

**Question.** The v6 staged-spec result (weak model: direct 23.8% -> staged 45.0%) runs the model
TWICE. Is the gain from the SPECIFICATION or just from a SECOND PASS? This control adds a spec-free
two-pass arm.

**Arms** (payroll_pipeline task, 26 invariants; model mimo-v2.5-free; n=6/arm):
- A0        : single direct generation.
- A_twopass : generate, then "review and improve" (NO spec). 2 passes, no spec.
- A1_staged : author SPEC.md, then implement from it. 2 passes, spec.

**Result (honest, INCONCLUSIVE):**

| Arm | mean rate | values |
|---|---|---|
| A0 | 0.769 | 0.96, 0.77, 0.00, 0.96, 0.96, 0.96 |
| A_twopass | 0.808 | 1.00, 0.96, 0.96, 0.00, 0.96, 0.96 |
| A1_staged | 0.333 | 0.00, 0.00, 1.00, 1.00, 0.00, 0.00 |

- staged − twopass = **−0.475** (staged worse)
- twopass − direct = +0.038 (tiny pure second-pass effect)

**Reading.** This does NOT confirm the v6 staged benefit — it reverses it. But the cause is model
instability, not the specification: A1_staged is BIMODAL (0.0 or 1.0). Half the runs the free-tier
model failed to build from SPEC.md at all (produced nothing / broken package -> 0.0); half were
perfect (1.0). The extra spec-authoring step gives the flaky free model one more place to stall.
This is the same free-tier flakiness documented in v8 ("catastrophic 0% builds swamp the approach
effect").

**Conclusion.** The two-pass control is INCONCLUSIVE on a free-tier model. A clean isolation of the
second-pass effect requires a reliable mid-strength PAID model with task headroom. Our tasks did not
afford this band: strong models (gpt-5-mini, deepseek) saturate (~1.0, no headroom); free-tier
models (mimo, north-mini) are unstable. Reported honestly in the paper (Section V-B and Threats) as
a limitation and necessary follow-up, NOT as support for the framework.

**Integrity note.** A build-dir collision bug was found and fixed mid-run: two parallel model
processes shared `build/` with identical cell names, so one process's rmtree wiped the other's build
before scoring (false 0.0). Fixed by per-model build dirs (`build/<model>/`). Re-run after the fix
produced the numbers above.
