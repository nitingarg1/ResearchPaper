# IEEE Formatting Specifications

Authoritative layout spec used by `scripts/to_ieee_docx.py` and Phase 6 compliance. Default format for this skill.

## Page & Columns
- Page size: A4 (210mm × 297mm) or US Letter (8.5" × 11")
- Margins: top 0.75", bottom 1.0", left/right 0.625"
- Two-column layout, ~0.25" (4.22mm) column separation
- Line spacing: single; no paragraph indentation, 3pt between paragraphs

## Fonts (Times New Roman throughout)
| Element | Size | Style |
|---|---|---|
| Title | 24pt | bold, centered |
| Author names | 11pt | centered |
| Section headings | 10pt | bold, roman-numbered (I., II.), small caps |
| Subsection headings | 10pt | italic (A., B.) |
| Body | 10pt | justified |
| Abstract / Index Terms | 9pt | lead in bold-italic |
| Figure/table captions | 8pt | centered |

## Structure
Abstract (100–250 words, self-contained) → Index Terms → I. Introduction → Related Work → Methodology → Results → Discussion → Conclusion → References. Conference 8–12 pp; journal 15–20+.

## Figures & Tables
- Figures centered, caption BELOW: `Fig. 1. ...`
- Tables centered, caption ABOVE: `Table 1: ...`, 8pt gridded
- Every figure/table referenced in text before it appears; sequential numbering

## Citations (IEEE numeric)
- In-text `[1]`, `[2, 7, 12]`; references numbered by citation order
- Journal: `[1] A. Author, "Title," Journal, vol. X, no. Y, pp. 1-9, Mon. Year.`
- Conf: `[2] B. Author, "Title," in Proc. Conf., City, Year, pp. 1-9.`
- 10 min / 15 recommended / 30 max; mix recent (≤5 yr) + foundational; DOI when available
