# ACM Formatting Specifications

Alternative format. Selected by the user in Phase 3. Drafting/verification support both formats; the `to_ieee_docx.py` exporter is IEEE-only (ACM export is a documented future extension — produce ACM as Markdown using these specs).

## Layout
- ACM conference proceedings (acmart, sigconf): two-column body, single-column abstract
- Letter page; font: Linux Libertine / Times-like, 9–10pt body
- Add **CCS Concepts** and **Keywords** blocks after the abstract

## Structure
Abstract → CCS Concepts → Keywords → Introduction → Related Work → Method → Evaluation → Discussion → Conclusion → References.

## Citations (ACM reference format)
- In-text numbered `[1]` or author-year per template
- Entry: `[1] A. Author. Year. Title. In Proc. Conf. ACM, pp. 1-9. https://doi.org/...`
- Include DOI; ACM requires it where available

## When to choose ACM vs IEEE
- ACM venues (CHI, SIGCOMM, KDD) → ACM. IEEE conferences/transactions → IEEE.
- If unsure, IEEE is the safer default for engineering topics.
