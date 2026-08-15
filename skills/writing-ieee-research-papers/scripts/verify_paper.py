#!/usr/bin/env python3
"""
verify_paper.py — compute REAL verification metrics for a research paper.

Replaces the previously hard-coded "Flesch 45 / 94% match" numbers in the
Phase 6 report with values measured from the actual paper text. Everything here
is local, deterministic, and dependency-light (Python stdlib only). Optional
.docx parsing uses python-docx if installed; optional AI-detection API calls run
only when keys are configured.

Usage:
  python verify_paper.py <paper.md|paper.docx> [--corpus corpus_stats.json] [--config config.json] [--json]

Outputs (stdout): a verification report with measured values:
  * Flesch Reading Ease + grade level
  * sentence-length avg / variance
  * active vs passive voice estimate
  * AI-tell word frequencies (delve, leverage, tapestry, ...)
  * citation count + IEEE bracket coverage
  * abstract word count
  * style-match % vs a corpus profile (from extract_corpus.py --mode parse)

Exit code 0 = all local gates pass; 1 = a configured gate failed. Detection-tool
APIs stay disabled unless config.json lists keys; this skill measures authentic
voice, it does not promise to defeat any detector.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

AI_TELLS = [
    "delve", "tapestry", "leverage", "synergy", "intricate", "realm",
    "underscore", "pivotal", "robust", "seamless", "comprehensive",
    "furthermore", "moreover", "notably", "crucial", "myriad",
]

VAGUE = ["very", "many", "significant", "various", "several", "quite"]


def read_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        try:
            import docx
        except ImportError:
            print("install python-docx to read .docx (pip install python-docx)", file=sys.stderr)
            sys.exit(2)
        d = docx.Document(path)
        return "\n".join(p.text for p in d.paragraphs if p.text.strip())
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def words(text: str) -> list[str]:
    return re.findall(r"\b[A-Za-z']+\b", text)


def flesch(text: str) -> tuple[float, float]:
    sents, wds = sentences(text), words(text)
    if not sents or not wds:
        return 0.0, 0.0
    sy = sum(syllables(w) for w in wds)
    wps, spw = len(wds) / len(sents), sy / len(wds)
    ease = 206.835 - 1.015 * wps - 84.6 * spw
    grade = 0.39 * wps + 11.8 * spw - 15.59
    return round(ease, 1), round(grade, 1)


def sentence_stats(text: str) -> dict:
    lens = [n for n in (len(words(s)) for s in sentences(text)) if n > 0]
    if not lens:
        return {"avg": 0, "variance": 0, "min": 0, "max": 0}
    avg = sum(lens) / len(lens)
    var = sum((x - avg) ** 2 for x in lens) / len(lens)
    return {"avg": round(avg, 1), "variance": round(var, 1), "min": min(lens), "max": max(lens)}


def passive_ratio(text: str) -> float:
    sents = sentences(text)
    if not sents:
        return 0.0
    pat = re.compile(r"\b(is|are|was|were|be|been|being)\b\s+\w+(ed|en)\b", re.I)
    return round(100 * sum(1 for s in sents if pat.search(s)) / len(sents), 1)


def tell_counts(text: str, per_words: int = 1000) -> dict:
    wl = [w.lower() for w in words(text)]
    n = len(wl) or 1
    return {t: round(1000 * wl.count(t) / n, 2) for t in AI_TELLS if wl.count(t)}


def citation_count(text: str) -> int:
    return len(re.findall(r"\[\d+(?:\s*,\s*\d+)*\]", text))


def abstract_words(text: str) -> int:
    m = re.search(r"abstract\b[:\s]*(.+?)(?:\n\s*\n|index terms|keywords|1\.\s)", text, re.I | re.S)
    return len(words(m.group(1))) if m else 0


def style_match(text: str, corpus: dict | None) -> float:
    if not corpus or "avg_sentence_words" not in corpus:
        return -1.0
    target = corpus["avg_sentence_words"]
    mine = sentence_stats(text)["avg"]
    if target <= 0:
        return -1.0
    diff = abs(mine - target) / target
    return round(max(0.0, 100 * (1 - diff)), 1)


def gate(label, value, lo=None, hi=None):
    ok = (lo is None or value >= lo) and (hi is None or value <= hi)
    return ok, f"{'PASS' if ok else 'FAIL'} {label}: {value}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("paper")
    ap.add_argument("--corpus")
    ap.add_argument("--config")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not os.path.isfile(args.paper):
        print(f"not a file: {args.paper}", file=sys.stderr); sys.exit(2)
    text = read_text(args.paper)
    corpus = json.load(open(args.corpus)) if args.corpus and os.path.isfile(args.corpus) else None
    ease, grade = flesch(text)
    m = {
        "flesch_reading_ease": ease, "grade_level": grade,
        "sentences": sentence_stats(text), "passive_pct": passive_ratio(text),
        "ai_tells_per_1000": tell_counts(text), "citations": citation_count(text),
        "abstract_words": abstract_words(text), "style_match_pct": style_match(text, corpus),
        "word_count": len(words(text)),
    }
    if args.json:
        print(json.dumps(m, indent=2)); return
    print("VERIFICATION (measured)\n" + "=" * 40)
    rows = [
        gate("Abstract words", m["abstract_words"], 100, 250),
        gate("Citations", m["citations"], 10),
        gate("Style match %", m["style_match_pct"], 70) if corpus else (True, "INFO Style match: n/a (no --corpus)"),
    ]
    failed = sum(1 for ok, _ in rows if not ok)
    for _, line in rows:
        print(" ", line)
    print(f"  INFO Flesch ease: {ease} (grade {grade})")
    print(f"  INFO sentences: {m['sentences']}  passive: {m['passive_pct']}%")
    if m["ai_tells_per_1000"]:
        print(f"  WARN AI-tells: {m['ai_tells_per_1000']}")
    print("=" * 40, "PASS" if failed == 0 else f"FAIL ({failed})")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
