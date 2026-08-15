#!/usr/bin/env python3
"""
Build per-section .docx files for Cureus resubmission.
Real Word tables + embedded figures so the author can copy-paste directly.
"""
import os, re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = "/Users/nitingarg/Personal/ResearchPapers/Mine/revision2-Cureus"
FIGS = os.path.join(BASE, "Figures_HD")
OUT  = os.path.join(BASE, "docx")
os.makedirs(OUT, exist_ok=True)

NAVY = RGBColor(0x3d, 0x5a, 0x80)

def new_doc():
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    return d

def add_heading(d, text, level=1):
    h = d.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = NAVY
    return h

def is_table_caption(line):
    return re.match(r'^Table (I|II|B1|B2)\.', line.strip())

def is_pipe_row(line):
    return "|" in line and line.strip() and not line.strip().startswith("[")

def add_pipe_table(d, rows):
    # rows = list of lists (cells)
    ncol = max(len(r) for r in rows)
    t = d.add_table(rows=0, cols=ncol)
    t.style = "Light Grid Accent 1"
    for ri, r in enumerate(rows):
        cells = t.add_row().cells
        for ci in range(ncol):
            val = r[ci] if ci < len(r) else ""
            cells[ci].text = val
            for p in cells[ci].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
                    if ri == 0:
                        run.font.bold = True
    return t

def figure_caption(line):
    m = re.match(r'^\[Figure (\d+):\s*(.+)\]$', line.strip())
    if m: return int(m.group(1)), m.group(2).strip()
    return None

def render_text_file(txt_path, docx_path, embed_figures=True, code_appendix=False):
    lines = open(txt_path, encoding="utf-8").read().split("\n")
    d = new_doc()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        # figure marker -> embed image + caption
        fc = figure_caption(line)
        if fc and embed_figures:
            num, cap = fc
            png = os.path.join(FIGS, {
                1: "Figure1_architecture.png",
                2: "Figure2_state_machine.png",
                3: "Figure3_EFT_sequence.png",
                4: "Figure4_idempotent_retry.png",
            }[num])
            if os.path.exists(png):
                p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run()
                run.add_picture(png, width=Inches(6.2))
            capp = d.add_paragraph()
            capp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cr = capp.add_run(f"Figure {num}. {cap}")
            cr.font.size = Pt(9); cr.font.bold = True
            i += 1
            continue

        # table caption -> caption then consume following pipe rows into a table
        if is_table_caption(line):
            capp = d.add_paragraph()
            cr = capp.add_run(stripped); cr.font.bold = True; cr.font.size = Pt(10)
            i += 1
            # skip blank
            while i < n and not lines[i].strip():
                i += 1
            rows = []
            while i < n and is_pipe_row(lines[i]):
                rows.append([c.strip() for c in lines[i].split("|")])
                i += 1
            if rows:
                add_pipe_table(d, rows)
                d.add_paragraph()
            continue

        # code appendix: render python block monospaced, STOP at Appendix B
        if code_appendix and (stripped.startswith("import ") or stripped.startswith("#!/")
                              or stripped.startswith('"""') or stripped.startswith("def ")):
            code_lines = []
            while i < n and not lines[i].strip().startswith("Appendix B"):
                code_lines.append(lines[i]); i += 1
            cp = d.add_paragraph()
            cr = cp.add_run("\n".join(code_lines).rstrip())
            cr.font.name = "Consolas"; cr.font.size = Pt(8)
            continue

        # normal heading heuristic: short line, no period, title-ish, followed by blank
        if stripped and len(stripped) < 70 and not stripped.endswith(".") \
           and not stripped.startswith("-") and not stripped.startswith("·") \
           and not stripped.startswith("[") and "|" not in stripped \
           and (i+1 < n and not lines[i+1].strip()) \
           and (i == 0 or not lines[i-1].strip()) \
           and re.match(r'^[A-Z0-9]', stripped) \
           and not stripped.endswith(","):
            # treat as subheading
            add_heading(d, stripped, level=2)
            i += 1
            continue

        if stripped == "":
            i += 1
            continue

        d.add_paragraph(line)
        i += 1

    d.save(docx_path)
    print("wrote", os.path.basename(docx_path))

# --- build each section ---
render_text_file(f"{BASE}/03_SECTION_Introduction.txt",  f"{OUT}/1_Introduction.docx",   embed_figures=False)
render_text_file(f"{BASE}/04_SECTION_TechnicalReport.txt",f"{OUT}/2_TechnicalReport.docx", embed_figures=True)
render_text_file(f"{BASE}/05_SECTION_Discussion.txt",     f"{OUT}/3_Discussion.docx",     embed_figures=False)
render_text_file(f"{BASE}/06_SECTION_Conclusions.txt",    f"{OUT}/4_Conclusions.docx",    embed_figures=False)
render_text_file(f"{BASE}/07_SECTION_Appendices.txt",     f"{OUT}/5_Appendices.docx",     embed_figures=False, code_appendix=True)

# small meta doc: title/abstract/keywords/references
meta = new_doc()
add_heading(meta, "Title", 2)
meta.add_paragraph(open(f"{BASE}/00_TITLE.txt",encoding="utf-8").read().strip())
add_heading(meta, "Abstract", 2)
meta.add_paragraph(open(f"{BASE}/01_ABSTRACT.txt",encoding="utf-8").read().strip())
add_heading(meta, "Keywords", 2)
meta.add_paragraph(open(f"{BASE}/02_KEYWORDS.txt",encoding="utf-8").read().strip())
add_heading(meta, "References", 2)
for ln in open(f"{BASE}/08_REFERENCES.txt",encoding="utf-8").read().split("\n"):
    if ln.strip(): meta.add_paragraph(ln)
meta.save(f"{OUT}/0_Title_Abstract_Keywords_References.docx")
print("wrote 0_Title_Abstract_Keywords_References.docx")
print("DONE ->", OUT)
