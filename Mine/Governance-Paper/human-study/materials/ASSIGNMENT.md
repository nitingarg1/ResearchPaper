# Assignment Sheet (coordinator fills before start)

Counterbalanced 2×2. Default rule: **odd reviewer IDs = Group 1, even IDs = Group 2.**
Every reviewer does exactly one **Baseline** review and one **Code-only** review, and each service
is seen in both conditions across the pool.

| Reviewer ID | Group | Review 1 | Review 2 |
|---|---|---|---|
| 1 | G1 | Service A — **Baseline** | Service B — **Code-only** |
| 2 | G2 | Service A — **Code-only** | Service B — **Baseline** |
| 3 | G1 | Service A — **Baseline** | Service B — **Code-only** |
| 4 | G2 | Service A — **Code-only** | Service B — **Baseline** |
| 5 | G1 | Service A — **Baseline** | Service B — **Code-only** |

> With 3 reviewers: use IDs 1,2,3. With 5: use all rows. Keep at least one G1 and one G2.

**For each reviewer, hand them:**
- `00-INSTRUCTIONS.md`
- `RESPONSE-SHEET.md` (their own copy)
- For the **Baseline** review: `01-SPECIFICATION.md` + the matching `02-CODE-serviceX.md`
- For the **Code-only** review: only the matching `02-CODE-serviceX.md` (NOT the specification)

**Do NOT hand them anything in `analysis/`.**

Tip: to keep conditions clean, have the reviewer finish Review 1 fully (and record times) before
you give them the Review 2 materials.
