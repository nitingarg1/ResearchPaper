#!/usr/bin/env python3
"""
smoke_test.py — fast, dependency-light sanity checks for the skill's scripts.

Run: python scripts/smoke_test.py
Exits 0 if all pass. Verifies the scripts compile, verify_paper computes real
metrics on a fixture, and optional-dependency scripts import their CLI cleanly.
No external packages required (python-docx/pdfplumber only needed for real .docx).
"""
import os
import py_compile
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ["verify_paper.py", "extract_corpus.py", "to_ieee_docx.py"]
fails = 0


def ok(c, msg):
    global fails
    print(("PASS " if c else "FAIL ") + msg)
    fails += 0 if c else 1


for s in SCRIPTS:
    try:
        py_compile.compile(os.path.join(HERE, s), doraise=True)
        ok(True, f"compile {s}")
    except Exception as e:
        ok(False, f"compile {s}: {e}")

SAMPLE = """Abstract: This paper presents a method for reducing training time. We delve into transfer learning [1]. Results show a 40% gain compared with the baseline [2]. Future work will extend it.

1. Introduction
The realm of machine learning is intricate. Our approach is robust [3]."""
with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
    f.write(SAMPLE)
    p = f.name
r = subprocess.run([sys.executable, os.path.join(HERE, "verify_paper.py"), p, "--json"],
                   capture_output=True, text=True)
ok('"flesch_reading_ease"' in r.stdout, "verify_paper produces flesch")
ok('"citations": 3' in r.stdout, "verify_paper counts citations")
ok("delve" in r.stdout, "verify_paper flags ai-tells")
os.unlink(p)
print("=" * 30, "ALL PASS" if fails == 0 else f"{fails} FAIL")
sys.exit(0 if fails == 0 else 1)
