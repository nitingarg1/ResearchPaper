#!/usr/bin/env python3
"""
to_ieee_docx.py — convert a finished paper .docx into IEEE two-column conference format.

Used by writing-ieee-research-papers to produce publication-ready layout. ACM is a
documented future format (see references/acm_formatting_specs.md); this exporter is
IEEE-only. Requires python-docx (+ Pillow for odd image headers).

Usage:
    python scripts/to_ieee_docx.py <input.docx> [output.docx]

Default output: <input_basename>.ieee.docx

What it does (style + layout only — never changes wording):
  * Letter page, IEEE margins (0.75/1.0/0.625/0.625 in), Times New Roman.
  * Full-width title + author band, then a continuous section break into TWO columns
    for the abstract through references.
  * Abstract/Index-Terms leads in bold-italic 9pt.
  * Converts decimal section numbers (1, 2 ...) to IEEE small-caps roman headings
    (I. INTRODUCTION ...), and decimal subsections (2.1 ...) to italic "A./B./C.".
  * Re-creates tables (8pt, gridded) with centered captions.
  * Re-embeds every figure (spanning both columns) with an IEEE "Fig. N." caption;
    images with non-JFIF/Exif headers are re-encoded so python-docx accepts them.
  * References rendered 8pt with a hanging indent.

Source-document expectations (matches paperWriter output / the humanized .docx):
  Heading 1 = title; the Body-Text lines after it = author block; Heading 2 = section
  ("Abstract", "Keywords:", "1. Introduction" ... "References:"); Heading 3 = subsection;
  Compact = bullet list. "Table N:" / "Figure N:" paragraphs are captions.
"""
import re, sys, io
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.image.exceptions import UnrecognizedImageError

ROMAN = {1:'I',2:'II',3:'III',4:'IV',5:'V',6:'VI',7:'VII',8:'VIII',9:'IX',10:'X',
         11:'XI',12:'XII',13:'XIII',14:'XIV',15:'XV'}


def set_cols(sectPr, num, space_twips=360):
    cols = sectPr.find(qn('w:cols'))
    if cols is None:
        cols = OxmlElement('w:cols'); sectPr.append(cols)
    cols.set(qn('w:num'), str(num)); cols.set(qn('w:space'), str(space_twips))
    cols.set(qn('w:equalWidth'), '1')


def set_margins(section):
    section.top_margin = Inches(0.75); section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(0.625); section.right_margin = Inches(0.625)


def image_stream(src_par, src_doc):
    """Return a BytesIO of the first embedded image in src_par, re-encoded if needed."""
    blips = src_par._p.findall('.//'+qn('a:blip'))
    if not blips:
        return None
    rId = blips[0].get(qn('r:embed'))
    if not rId:
        return None
    blob = src_par.part.related_parts[rId].blob
    return io.BytesIO(blob)


def add_picture_safe(run, stream, width):
    stream.seek(0)
    try:
        run.add_picture(stream, width=width)
    except UnrecognizedImageError:
        from PIL import Image
        stream.seek(0)
        im = Image.open(stream).convert('RGB')
        buf = io.BytesIO(); im.save(buf, format='PNG'); buf.seek(0)
        run.add_picture(buf, width=width)


def convert(src_path, out_path):
    src = Document(src_path)
    blocks = []
    for child in src.element.body.iterchildren():
        if child.tag == qn('w:p'):
            blocks.append(('p', Paragraph(child, src)))
        elif child.tag == qn('w:tbl'):
            blocks.append(('tbl', Table(child, src)))

    def has_drawing(par):
        return bool(par._p.findall('.//'+qn('w:drawing')))

    doc = Document()
    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'; normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(0); normal.paragraph_format.space_before = Pt(0)
    rf = normal.element.get_or_add_rPr().get_or_add_rFonts()
    rf.set(qn('w:ascii'), 'Times New Roman'); rf.set(qn('w:hAnsi'), 'Times New Roman')

    s0 = doc.sections[0]
    s0.page_height = Inches(11); s0.page_width = Inches(8.5); set_margins(s0)
    single_col = set()

    def add_para(align=None, sa=0, sb=0, fi=None, justify=False):
        p = doc.add_paragraph(); pf = p.paragraph_format
        pf.space_after = Pt(sa); pf.space_before = Pt(sb); pf.line_spacing = 1.0
        if justify: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if align is not None: p.alignment = align
        if fi is not None: pf.first_line_indent = Inches(fi)
        return p

    def run(p, text, size=10, bold=False, italic=False, sc=False):
        r = p.add_run(text); r.font.name = 'Times New Roman'; r.font.size = Pt(size)
        r.bold = bold; r.italic = italic
        if sc: r.font.element.get_or_add_rPr().append(OxmlElement('w:smallCaps'))
        return r

    # title
    title = next((o.text.strip() for k, o in blocks
                  if k == 'p' and o.style.name == 'Heading 1' and o.text.strip()), 'Title')
    pt = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, sa=6); run(pt, title, size=20)

    # author block (Body-Text lines between title and Abstract)
    authors = []; seen = False
    for k, o in blocks:
        if k != 'p': continue
        s, t = o.style.name, o.text.strip()
        if s == 'Heading 1': seen = True; continue
        if seen:
            if s == 'Heading 2' and t.lower().startswith('abstract'): break
            if t: authors.append(t)
    if authors:
        pa = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, sb=2, sa=2); run(pa, authors[0], size=11)
        for extra in authors[1:]:
            pe = add_para(align=WD_ALIGN_PARAGRAPH.CENTER)
            run(pe, extra, size=10, italic=extra.lower().startswith('email'))

    # continuous break -> 2 columns
    doc.add_section(WD_SECTION.CONTINUOUS); set_margins(doc.sections[1])
    single_col.add(0)

    sec_num = 0; sub = 0; refs = False; started = False; in_fig = False

    def open_fig():
        nonlocal in_fig
        doc.add_section(WD_SECTION.CONTINUOUS); set_margins(doc.sections[-1])
        single_col.add(len(doc.sections)-1); in_fig = True

    def close_fig():
        nonlocal in_fig
        doc.add_section(WD_SECTION.CONTINUOUS); set_margins(doc.sections[-1]); in_fig = False

    def caption(text):
        p = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, sb=4, sa=6); run(p, text, size=9)

    def copy_table(src_tbl):
        t = doc.add_table(rows=len(src_tbl.rows), cols=len(src_tbl.columns))
        t.style = 'Table Grid'; t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for i, row in enumerate(src_tbl.rows):
            for j, cell in enumerate(row.cells):
                tc = t.cell(i, j); tc.text = ''
                pr = tc.paragraphs[0]; pr.paragraph_format.space_after = Pt(0)
                r = pr.add_run(cell.text.strip()); r.font.name = 'Times New Roman'; r.font.size = Pt(8)
                if i == 0: r.bold = True

    for k, o in blocks:
        if k == 'tbl':
            if in_fig: close_fig()
            copy_table(o); add_para(sa=4); continue
        s, t = o.style.name, o.text.strip()
        if s == 'Heading 1': continue
        if has_drawing(o):
            stream = image_stream(o, src)
            if stream is not None:
                open_fig()
                p = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, sb=4, sa=2)
                add_picture_safe(p.add_run(), stream, Inches(6.5))
                continue
        if not t: continue
        low = t.lower()
        if s == 'Heading 2' and low.startswith('abstract'): started = True; continue
        if s == 'Heading 2' and low.startswith('reference'):
            if in_fig: close_fig()
            refs = True
            p = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, sb=10, sa=4); run(p, 'References', size=10, sc=True)
            continue
        if not started: continue
        if re.match(r'^Figure\s+\d+\s*:', t):
            caption(re.sub(r'^Figure\s+(\d+)\s*:\s*', lambda m: f'Fig. {m.group(1)}. ', t))
            if in_fig: close_fig()
            continue
        if in_fig: close_fig()
        if refs:
            p = add_para(justify=True)
            p.paragraph_format.left_indent = Inches(0.16); p.paragraph_format.first_line_indent = Inches(-0.16)
            run(p, t, size=8); continue
        if s == 'Heading 2':
            m = re.match(r'^(\d+)\.?\s+(.*)$', t)
            if m:
                sec_num = int(m.group(1)); sub = 0
            else:
                sec_num += 1
            name = m.group(2) if m else t
            p = add_para(align=WD_ALIGN_PARAGRAPH.CENTER, sb=10, sa=4)
            run(p, f'{ROMAN.get(sec_num, str(sec_num))}.  ', size=10); run(p, name.upper(), size=10, sc=True)
            continue
        if s == 'Heading 3':
            sub += 1; name = re.sub(r'^\d+\.\d+\s+', '', t)
            p = add_para(sb=6, sa=2, fi=0)
            run(p, f'{chr(ord("A")+sub-1)}. ', size=10, italic=True); run(p, name, size=10, italic=True)
            continue
        if low.startswith('keywords') or low.startswith('index terms'):
            kw = t.split(':', 1)[1].strip() if ':' in t else t
            p = add_para(justify=True, fi=0, sb=2, sa=6)
            run(p, 'Index Terms—', size=9, bold=True, italic=True); run(p, kw, size=9, italic=True); continue
        if sec_num == 0 and s in ('First Paragraph', 'Body Text'):
            p = add_para(justify=True, fi=0, sa=2)
            run(p, 'Abstract—', size=9, bold=True, italic=True); run(p, t, size=9); continue
        if re.match(r'^Table\s+\d', t):
            caption(t); continue
        if s == 'Compact':
            p = add_para(fi=0)
            p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.first_line_indent = Inches(-0.15)
            run(p, '\u2022 ', size=10)
            if o.runs:
                for r in o.runs:
                    if r.text: run(p, r.text, size=10, bold=bool(r.bold), italic=bool(r.italic))
            else:
                run(p, t, size=10)
            continue
        # default body paragraph
        p = add_para(justify=True, fi=0.2)
        if o.runs:
            for r in o.runs:
                if r.text: run(p, r.text, size=10, bold=bool(r.bold), italic=bool(r.italic))
        else:
            run(p, t, size=10)

    if in_fig: close_fig()
    for i, sec in enumerate(doc.sections):
        set_cols(sec._sectPr, 1 if i in single_col else 2)

    doc.save(out_path)
    return doc, single_col


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    src = sys.argv[1]
    if len(sys.argv) >= 3:
        out = sys.argv[2]
    else:
        out = re.sub(r'\.docx$', '', src, flags=re.I) + '.ieee.docx'
    doc, single = convert(src, out)
    print(f'Saved IEEE format -> {out}')
    print(f'  sections={len(doc.sections)} (single-column: {sorted(single)}), tables={len(doc.tables)}')


if __name__ == '__main__':
    main()
