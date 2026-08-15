r"""
extract_corpus.py — corpus/style helper for writing-ieee-research-papers.

Builds the quantified style profile that Phase 3 uses to match your voice,
producing real stats (avg sentence length, headings) instead of guesses.

Modes:
  parse       Extract plain text + structural stats from .pdf / .docx / .md
              into JSON. Run on Sample/ and Mine/ to get corpus_stats; feed
              the avg_sentence_words to verify_paper.py --corpus.
  anonymize   Strip PII from your writing samples (.eml, .msg, .txt, .md) and
              write *.anon.txt + a keymap JSON before any analysis.

Usage:
  python scripts/extract_corpus.py --mode parse     --in /path/to/Sample
  python scripts/extract_corpus.py --mode anonymize --in /path/to/Mine
  # parse writes <in>/_parsed/_summary.json — copy a paper's stats to corpus_stats.json

Dependencies (optional, lazy-imported): pip install python-docx pdfplumber

The anonymizer is regex-based and conservative — always review *.anon.txt before
feeding it onward. The keymap JSON is private; do NOT commit it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from email import policy
from email.parser import BytesParser

# ---------- Parsing (.docx / .pdf / .md) ----------

def parse_docx(path: str) -> list[dict]:
    import docx
    d = docx.Document(path)
    out = []
    for p in d.paragraphs:
        if p.text.strip():
            out.append({"style": (p.style.name if p.style else ""), "text": p.text})
    return out

def parse_pdf(path: str) -> list[dict]:
    import pdfplumber
    out = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            for line in text.split("\n"):
                line = line.strip()
                if line:
                    out.append({"page": i, "text": line})
    return out

def parse_md(path: str) -> list[dict]:
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip()
            if line:
                out.append({"text": line})
    return out

def stats_for(paras: list[dict]) -> dict:
    text = " ".join(p["text"] for p in paras)
    words = re.findall(r"\b\w+\b", text)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    sent_lens = [len(re.findall(r"\b\w+\b", s)) for s in sents]
    avg = sum(sent_lens) / len(sent_lens) if sent_lens else 0.0
    headings = [
        p["text"] for p in paras
        if len(p["text"]) < 80 and re.match(r"^(\d+\.|[A-Z][A-Z\s]{4,}$|[IVX]+\.\s)", p["text"])
    ]
    return {
        "paragraphs": len(paras),
        "words": len(words),
        "sentences": len(sent_lens),
        "avg_sentence_words": round(avg, 1),
        "headings_sample": headings[:30],
    }

def do_parse(in_dir: str) -> None:
    out_dir = os.path.join(in_dir, "_parsed")
    os.makedirs(out_dir, exist_ok=True)
    summary: dict[str, dict] = {}
    for fname in os.listdir(in_dir):
        full = os.path.join(in_dir, fname)
        if not os.path.isfile(full):
            continue
        base, ext = os.path.splitext(fname)
        ext = ext.lower()
        try:
            if ext == ".docx":
                paras = parse_docx(full)
            elif ext == ".pdf":
                paras = parse_pdf(full)
            elif ext == ".md":
                paras = parse_md(full)
            else:
                continue
        except Exception as exc:
            summary[fname] = {"error": str(exc)}
            continue
        with open(os.path.join(out_dir, f"{base}.json"), "w", encoding="utf-8") as fh:
            json.dump(paras, fh, ensure_ascii=False, indent=2)
        summary[fname] = stats_for(paras)
    with open(os.path.join(out_dir, "_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2))

# ---------- Anonymization (.eml / .msg / .txt / .md) ----------

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3}[\s.-]?\d{4}(?!\d)")
URL_RE = re.compile(r"https?://\S+")
PATH_RE = re.compile(r"(?:[A-Za-z]:\\|/)[\w./\\-]+")
TICKET_RE = re.compile(r"\b(?:PR|MR|JIRA|BUG|TICKET|ISSUE)[-_# ]?\d{2,}\b", re.IGNORECASE)
DATE_RE = re.compile(r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|"
                     r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{2,4})\b")
QUOTED_LINE_RE = re.compile(r"^\s*>.*$", re.MULTILINE)

# Naive proper-noun heuristic: Capitalized word followed by Capitalized word (likely full name)
NAME_RE = re.compile(r"\b([A-Z][a-z]{1,15})\s+([A-Z][a-z]{1,15})\b")

def load_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".eml":
        with open(path, "rb") as fh:
            msg = BytesParser(policy=policy.default).parse(fh)
        if msg.is_multipart():
            parts = []
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    parts.append(part.get_content())
            return "\n".join(parts)
        return msg.get_content()
    if ext == ".msg":
        # .msg is Outlook binary; rely on extract_msg if installed
        try:
            import extract_msg  # type: ignore
            m = extract_msg.Message(path)
            return m.body or ""
        except ImportError:
            print(f"[skip] {path}: install extract_msg to parse .msg files", file=sys.stderr)
            return ""
    # txt/md
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()

def anonymize(text: str, keymap: dict) -> str:
    text = QUOTED_LINE_RE.sub("", text)
    text = URL_RE.sub("<URL>", text)
    text = EMAIL_RE.sub("<EMAIL>", text)
    text = PHONE_RE.sub("<PHONE>", text)
    text = PATH_RE.sub("<PATH>", text)
    text = TICKET_RE.sub("<TICKET>", text)
    text = DATE_RE.sub("<DATE>", text)

    def name_sub(m: re.Match) -> str:
        full = f"{m.group(1)} {m.group(2)}"
        if full not in keymap["names"]:
            keymap["names"][full] = f"<PERSON_{len(keymap['names']) + 1}>"
        return keymap["names"][full]

    text = NAME_RE.sub(name_sub, text)
    return text

def do_anonymize(in_dir: str) -> None:
    keymap = {"names": {}}
    for fname in os.listdir(in_dir):
        full = os.path.join(in_dir, fname)
        if not os.path.isfile(full) or fname.endswith(".anon.txt") or fname.startswith("_"):
            continue
        ext = os.path.splitext(fname)[1].lower()
        if ext not in {".eml", ".msg", ".txt", ".md"}:
            continue
        body = load_text(full)
        if not body.strip():
            continue
        anon = anonymize(body, keymap)
        out_path = os.path.join(in_dir, os.path.splitext(fname)[0] + ".anon.txt")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(anon)
        print(f"[ok] {fname} -> {os.path.basename(out_path)}")
    with open(os.path.join(in_dir, "_anon_keymap.json"), "w", encoding="utf-8") as fh:
        json.dump(keymap, fh, ensure_ascii=False, indent=2)
    print(f"[ok] keymap -> _anon_keymap.json (do NOT commit)")

# ---------- CLI ----------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["parse", "anonymize"], required=True)
    ap.add_argument("--in", dest="in_dir", required=True, help="input directory")
    args = ap.parse_args()
    if not os.path.isdir(args.in_dir):
        print(f"not a directory: {args.in_dir}", file=sys.stderr)
        sys.exit(2)
    if args.mode == "parse":
        do_parse(args.in_dir)
    else:
        do_anonymize(args.in_dir)

if __name__ == "__main__":
    main()
